"""Read a package: its files, and what each one imports from inside the package."""

from __future__ import annotations

import ast
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path

from problem import Problem

SKIPPED_FOLDERS = {"tests", "test", "migrations", "node_modules", "__pycache__", "venv", "build", "dist"}


@dataclass(frozen=True)
class Import:
    """An import of something inside the package. `target` is ("chat", "logic", ...)."""

    target: tuple[str, ...]
    line: int


@dataclass
class Module:
    path: str  # relative to the package, for example chat/logic.py
    parts: tuple[str, ...]  # ("chat", "logic")
    lines: int
    tree: ast.Module
    imports: list[Import] = field(default_factory=list)


def python_files(package: Path) -> Iterator[Path]:
    for path in sorted(package.rglob("*.py")):
        folders = path.relative_to(package).parts[:-1]
        if not any(f in SKIPPED_FOLDERS or f.startswith(".") for f in folders):
            yield path


def read(package: Path) -> tuple[list[Module], list[Problem]]:
    modules, problems = [], []
    for path in python_files(package):
        rel = path.relative_to(package)
        text = path.read_text(encoding="utf-8")
        try:
            tree = ast.parse(text)
        except SyntaxError as e:
            problems.append(Problem("syntax", rel.as_posix(), e.lineno or 1, f"cannot be read: {e.msg}", "make it valid Python."))
            continue
        module = Module(rel.as_posix(), rel.with_suffix("").parts, len(text.splitlines()), tree)
        module.imports = list(local_imports(package, module))
        modules.append(module)
    return modules, problems


def local_imports(package: Path, module: Module) -> Iterator[Import]:
    for node in ast.walk(module.tree):
        if isinstance(node, ast.Import):
            for name in node.names:
                target = inside(package, tuple(name.name.split(".")))
                if target:
                    yield Import(target, node.lineno)
        elif isinstance(node, ast.ImportFrom):
            base = from_base(package, module, node)
            if base is not None:
                for name in node.names:
                    yield Import((*base, name.name), node.lineno)


def from_base(package: Path, module: Module, node: ast.ImportFrom) -> tuple[str, ...] | None:
    """Where `from X import` points, inside the package, or None when it is outside."""
    named = tuple(node.module.split(".")) if node.module else ()
    if not node.level:
        return inside(package, named)
    here = module.parts[: -node.level]
    return (*here, *named) if node.level <= len(module.parts) else None


def inside(package: Path, parts: tuple[str, ...]) -> tuple[str, ...] | None:
    """Strip the package's own name (`api.chat.logic` is `chat.logic`), or None for other code."""
    folders = package.parts
    for size in range(min(len(parts), len(folders)), 0, -1):
        if parts[:size] == folders[-size:]:
            return parts[size:]
    # An app run from inside its own folder imports `chat.logic` directly. A real package
    # cannot, so there `import email` is the standard library even next to an email/ feature.
    if not (package / "__init__.py").exists() and exists(package, parts[0]):
        return parts
    return None


def exists(package: Path, name: str) -> bool:
    return (package / name).is_dir() or (package / f"{name}.py").is_file()
