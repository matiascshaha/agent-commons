from __future__ import annotations

import ast
from collections.abc import Iterator
from pathlib import Path

from problem import Problem
from source import Module, exists

LONG_FILE_LINES = 400  # where a warning starts; not a limit
LONG_FUNCTION_LINES = 50
VAGUE_NAMES = {"util", "utils", "helper", "helpers", "common", "misc"}

Uses = dict[str, dict[str, tuple[str, int]]]  # user -> used -> the file and line of the first import


def check_names(modules: list[Module]) -> Iterator[Problem]:
    seen = set()
    for module in modules:
        for depth, name in enumerate(module.parts, start=1):
            is_file = depth == len(module.parts)
            path = module.path if is_file else "/".join(module.parts[:depth])
            if name.lower() in VAGUE_NAMES and path not in seen:
                seen.add(path)
                yield Problem("names", path, 1, f"`{name}` could hold anything.", "name it after what it does, or move each piece to the feature that owns it.")


def check_size(modules: list[Module]) -> Iterator[Problem]:
    for module in modules:
        if module.lines > LONG_FILE_LINES:
            yield Problem("size", module.path, 1, f"{module.lines} lines.", "if it does more than one job, split it where the jobs divide. If it reads as one thing, leave it.")
        for node in ast.walk(module.tree):
            if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
                lines = (node.end_lineno or node.lineno) - node.lineno + 1
                if lines > LONG_FUNCTION_LINES:
                    yield Problem("size", module.path, node.lineno, f"`{node.name}` is {lines} lines.", "pull out a part only if it makes sense without the rest. If it reads top to bottom, leave it.")


def check_loops(modules: list[Module], package: Path) -> Iterator[Problem]:
    yield from find_loops(dependencies(modules, package))


def dependencies(modules: list[Module], package: Path) -> Uses:
    uses: Uses = {}
    for module in modules:
        user = module.parts[0]
        for found in module.imports:
            used = found.target[0] if found.target else user
            if used != user and exists(package, used):
                uses.setdefault(user, {}).setdefault(used, (module.path, found.line))
    return uses


def find_loops(uses: Uses) -> Iterator[Problem]:
    reported = set()
    for start in sorted(uses):
        loop = shortest_loop(uses, start)
        if loop and frozenset(loop) not in reported:
            reported.add(frozenset(loop))
            yield loop_problem(uses, loop)


def loop_problem(uses: Uses, loop: list[str]) -> Problem:
    path, line = uses[loop[0]][loop[1]]
    return Problem("loops", path, line, f"{' -> '.join([*loop, loop[0]])} depend on each other.", "make one of them stop needing the other. If neither can, the split is wrong: ask whoever owns the architecture.")


def shortest_loop(uses: Uses, start: str) -> list[str] | None:
    paths = [[start]]
    visited = {start}
    while paths:
        path = paths.pop(0)
        for used in sorted(uses.get(path[-1], {})):
            if used == start:
                return path
            if used not in visited:
                visited.add(used)
                paths.append([*path, used])
    return None
