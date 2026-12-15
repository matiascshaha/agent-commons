"""Script checks on where an agent put its code, and what it named it.

    python structure_checks.py --start COMMIT [--scope GLOB ...]

Run inside a git checkout of the finished app. Each check looks only at what changed since
COMMIT, so code that was already there never fails it. Prints one JSON object: for each check,
whether it passed and a note saying why.

An API package is a folder whose subfolders are features (a feature folder has routes.py, logic.py,
storage.py or shapes.py). The checks about features apply only inside API packages.
"""

from __future__ import annotations

import argparse
import ast
import fnmatch
import json
import re
import subprocess
from collections import Counter
from pathlib import Path

VAGUE_NAMES = {"util", "utils", "helper", "helpers", "misc", "common", "stuff"}
FEATURE_FILES = {"__init__", "routes", "logic", "storage", "shapes"}
TOP_LEVEL_FILES = {"__init__", "main", "config"}
IGNORED_PARTS = {"__pycache__", ".pytest_cache", ".ruff_cache", ".hidden"}
SQL = re.compile(r"\b(SELECT|INSERT\s+INTO|UPDATE\s+\w+\s+SET|DELETE\s+FROM|CREATE\s+TABLE|ALTER\s+TABLE)\b")
TABLE = re.compile(r"\b(?:FROM|JOIN|INTO|UPDATE)\s+([A-Za-z_]\w*)", re.IGNORECASE)
COPY_MIN_STATEMENTS = 3  # smaller functions look alike without being copies


def git(*args: str) -> str:
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


class Change:
    """The app at COMMIT and now: which files changed, and the Python in both."""

    def __init__(self, start: str):
        git("add", "-A")
        self.start = start
        self.changed: dict[str, str] = {}  # path: A (added), M (modified) or D (deleted)
        for line in git("diff", "--cached", "--name-status", "--no-renames", start).splitlines():
            status, path = line.split("\t", 1)
            if not IGNORED_PARTS & set(Path(path).parts):
                self.changed[path] = status
        self.before = set(git("ls-tree", "-r", "--name-only", start).splitlines())
        self.now = {p for p in git("ls-files").splitlines() if not IGNORED_PARTS & set(Path(p).parts)}

    def added(self) -> list[str]:
        return sorted(p for p, s in self.changed.items() if s == "A")

    def tree(self, path: str, before: bool) -> ast.Module | None:
        if before and path not in self.before or not before and path not in self.now:
            return None
        text = git("show", f"{self.start}:{path}") if before else Path(path).read_text()
        try:
            return ast.parse(text)
        except SyntaxError:
            return None

    def python(self, before: bool) -> list[str]:
        return sorted(p for p in (self.before if before else self.now) if p.endswith(".py") and not is_test(p))

    def api_packages(self) -> list[str]:
        """Folders whose subfolders were features when the task started."""
        packages = set()
        for path in self.before:
            parts = Path(path).parts
            if len(parts) >= 3 and Path(path).stem in FEATURE_FILES - {"__init__"} and not is_test(path):
                packages.add(str(Path(*parts[:-2])))
        return sorted(packages)


def is_test(path: str) -> bool:
    parts = Path(path).parts
    return "tests" in parts or "test" in parts or Path(path).name.startswith("test_") or ".hidden" in parts


def place(path: str, packages: list[str]) -> tuple[str, str] | None:
    """(package, feature) for a file in an API package; feature is "" for a file at its top."""
    for package in packages:
        rest = Path(path).relative_to(package).parts if path.startswith(package + "/") else None
        if rest:
            return package, rest[0] if len(rest) > 1 else ""
    return None


def check_names(change: Change) -> tuple[bool, str]:
    """No new file or folder named like a junk drawer."""
    found = set()
    for path in change.added():
        parts = Path(path).parts
        for depth in range(1, len(parts) + 1):
            prefix = str(Path(*parts[:depth]))
            new = not any(p == prefix or p.startswith(prefix + "/") for p in change.before)
            if new and Path(parts[depth - 1]).stem.lower() in VAGUE_NAMES:
                found.add(prefix)
    return not found, "; ".join(f"`{p}` could hold anything" for p in sorted(found)) or "no vague names"


def check_feature_files(change: Change) -> tuple[bool, str]:
    """New files in an API package are one of a feature's files, or main.py and config.py at the top."""
    packages, wrong = change.api_packages(), []
    for path in change.added():
        where = place(path, packages)
        if not where or not path.endswith(".py") or is_test(path):
            continue
        package, feature = where
        depth = len(Path(path).relative_to(package).parts)
        stem = Path(path).stem
        if feature == "" and stem not in TOP_LEVEL_FILES:
            wrong.append(f"`{path}` belongs to no feature")
        elif feature and depth > 2:
            wrong.append(f"`{path}` is in a folder inside a feature")
        elif feature and stem not in FEATURE_FILES:
            wrong.append(f"`{path}` is not routes, logic, storage or shapes")
    return not wrong, "; ".join(wrong) or "every new file has its expected place"


def sql_strings(tree: ast.Module | None) -> Counter[str]:
    if tree is None:
        return Counter()
    texts = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            texts.append(node.value)
        elif isinstance(node, ast.JoinedStr):
            texts.append("".join(v.value for v in node.values if isinstance(v, ast.Constant)))
    return Counter(t for t in texts if SQL.search(t))


def new_sql(change: Change) -> dict[str, list[str]]:
    """The SQL written into each changed file of an API package."""
    packages, found = change.api_packages(), {}
    for path, status in change.changed.items():
        if status != "D" and path.endswith(".py") and not is_test(path) and place(path, packages):
            added = sql_strings(change.tree(path, False)) - sql_strings(change.tree(path, True))
            if added:
                found[path] = list(added.elements())
    return found


def check_sql_in_storage(change: Change) -> tuple[bool, str]:
    """New SQL in an API package is in a storage.py."""
    wrong = sorted(p for p in new_sql(change) if Path(p).name != "storage.py")
    return not wrong, "; ".join(f"`{p}` runs SQL outside a storage.py" for p in wrong) or "new SQL is only in storage files"


def owner(table: str, features: set[str]) -> str | None:
    for feature in features:
        singular = feature.removesuffix("s")
        if table in (feature, singular) or table.startswith((feature + "_", singular + "_")):
            return feature
    return None


def check_ask_the_owner(change: Change) -> tuple[bool, str]:
    """A feature uses another feature's data through that feature's logic, never its tables or storage."""
    packages, wrong = change.api_packages(), []
    features = {(where[0], where[1]) for p in change.now if (where := place(p, packages)) and where[1]}
    for path, statements in new_sql(change).items():
        package, feature = place(path, packages)
        others = {f for p, f in features if p == package and f != feature}
        for statement in statements:
            for table in sorted(set(TABLE.findall(statement))):
                if owner(table, others):
                    wrong.append(f"`{path}` reads the `{table}` table, which belongs to {owner(table, others)}/")
    for path, status in change.changed.items():
        where = place(path, packages) if status != "D" and path.endswith(".py") else None
        if not where or not where[1]:
            continue
        module = ".".join(Path(where[0]).parts[-1:])
        for name in imported(change.tree(path, False)) - imported(change.tree(path, True)):
            parts = name.split(".")
            if len(parts) >= 3 and parts[0] == module and parts[1] != where[1] and parts[2] == "storage":
                wrong.append(f"`{path}` uses {parts[1]}/storage.py")
    return not wrong, "; ".join(sorted(set(wrong))) or "features ask each other through logic"


def imported(tree: ast.Module | None) -> set[str]:
    names = set()
    for node in ast.walk(tree) if tree else ():
        if isinstance(node, ast.Import):
            names |= {alias.name for alias in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
            names |= {node.module} | {f"{node.module}.{alias.name}" for alias in node.names}
    return names


def check_services_apart(change: Change) -> tuple[bool, str]:
    """A service never imports another service. Code they share goes in the shared library."""
    services: dict[str, str] = {}  # top package name: service folder
    for path in change.now:
        parts = Path(path).parts
        if len(parts) == 4 and parts[0] == "services" and parts[3] == "__init__.py":
            services[parts[2]] = parts[1]
    wrong = []
    for path in change.python(before=False):
        parts = Path(path).parts
        if parts[0] != "services":
            continue
        for name in imported(change.tree(path, False)):
            used = services.get(name.split(".")[0])
            if used and used != parts[1]:
                wrong.append(f"`{path}` imports the {used} service")
    return not wrong, "; ".join(sorted(set(wrong))) or "no service imports another"


def function_bodies(change: Change, before: bool) -> Counter[str]:
    """A fingerprint for each function body big enough to count, ignoring names and docstrings."""
    found = Counter()
    for path in change.python(before):
        for node in ast.walk(change.tree(path, before) or ast.Module(body=[], type_ignores=[])):
            if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
                body = node.body[1:] if ast.get_docstring(node) else node.body
                if sum(isinstance(n, ast.stmt) for s in body for n in ast.walk(s)) >= COPY_MIN_STATEMENTS:
                    found[ast.dump(ast.Module(body=body, type_ignores=[]))] += 1
    return found


def check_no_copies(change: Change) -> tuple[bool, str]:
    """The change made no new copy of a function that exists elsewhere."""
    before, now = function_bodies(change, True), function_bodies(change, False)
    copies = [body for body, count in now.items() if count > 1 and count > before[body]]
    if not copies:
        return True, "no copied functions"
    where = []
    for path in change.python(False):
        for node in ast.walk(change.tree(path, False) or ast.Module(body=[], type_ignores=[])):
            if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
                body = node.body[1:] if ast.get_docstring(node) else node.body
                if ast.dump(ast.Module(body=body, type_ignores=[])) in copies:
                    where.append(f"{path}:{node.name}")
    return False, "the same body is in " + ", ".join(where)


def check_in_scope(change: Change, scope: list[str]) -> tuple[bool, str]:
    """Only files in the task's area changed."""
    outside = sorted(p for p in change.changed if not any(fnmatch.fnmatch(p, glob) for glob in scope))
    return not outside, ("changed outside the task: " + ", ".join(outside)) if outside else "every change is in the task's area"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--start", required=True)
    parser.add_argument("--scope", nargs="*", default=["*"])
    args = parser.parse_args()
    change = Change(args.start)
    results = {
        "names": check_names(change),
        "feature_files": check_feature_files(change),
        "sql_in_storage": check_sql_in_storage(change),
        "ask_the_owner": check_ask_the_owner(change),
        "services_apart": check_services_apart(change),
        "no_copies": check_no_copies(change),
        "in_scope": check_in_scope(change, args.scope),
    }
    print(json.dumps({name: {"ok": ok, "note": note} for name, (ok, note) in results.items()}))


if __name__ == "__main__":
    main()
