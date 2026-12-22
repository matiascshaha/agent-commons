from __future__ import annotations

import ast
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path

from problem import Problem

SKIPPED_FOLDERS = {"tests", "test", "migrations", "node_modules", "__pycache__", "venv", "build", "dist"}


@dataclass(frozen=True)
class Import:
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
        if path.is_file() and not any(f in SKIPPED_FOLDERS or f.startswith(".") for f in folders):
            yield path


def read(package: Path) -> tuple[list[Module], list[Problem]]:
    modules, problems = [], []
    for path in python_files(package):
        rel = path.relative_to(package)
        try:
            text = path.read_text(encoding="utf-8")
            tree = ast.parse(text)
        except (SyntaxError, ValueError, RecursionError) as e:
            line, reason = getattr(e, "lineno", None) or 1, getattr(e, "msg", None) or str(e)
            problems.append(Problem("syntax", rel.as_posix(), line, f"cannot be read: {reason}", "make it valid Python."))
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
    named = tuple(node.module.split(".")) if node.module else ()
    if not node.level:
        return inside(package, named)
    here = module.parts[: -node.level]
    return (*here, *named) if node.level <= len(module.parts) else None


def inside(package: Path, parts: tuple[str, ...]) -> tuple[str, ...] | None:
    folders = package.parts
    for size in range(min(len(parts), len(folders)), 0, -1):
        if parts[:size] == folders[-size:]:
            return parts[size:]
    run_from_own_folder = not (package / "__init__.py").exists()
    if run_from_own_folder and exists(package, parts[0]):
        return parts
    return None


def exists(package: Path, name: str) -> bool:
    return (package / name).is_dir() or (package / f"{name}.py").is_file()
