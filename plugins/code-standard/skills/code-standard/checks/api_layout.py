"""Checks for the API layout, described in layouts/api.md."""

from __future__ import annotations

import ast
from collections.abc import Iterator
from pathlib import Path

from problem import Problem
from source import Import, Module, exists

TOP_LEVEL_FILES = {"main", "config", "__init__", "__main__"}
NOT_FEATURES = {"database", "shared"}
OPEN_TO_OTHERS = {"logic", "shapes"}


def check_api(modules: list[Module], package: Path) -> Iterator[Problem]:
    for module in modules:
        if len(module.parts) == 1 and module.parts[0] not in TOP_LEVEL_FILES:
            yield Problem("layout", module.path, 1, "belongs to no feature.", "move it into the folder of the feature it serves. Only main.py and config.py sit at the top.")
        if module.parts[-1] != "routes" and module.parts[0] != "main":
            yield from routes_elsewhere(module)
        for found in module.imports:
            problem = wrong_import(module, found, package)
            if problem:
                yield problem


def routes_elsewhere(module: Module) -> Iterator[Problem]:
    for node in ast.walk(module.tree):
        if isinstance(node, ast.ImportFrom) and node.module == "fastapi" and any(n.name == "APIRouter" for n in node.names):
            yield Problem("layout", module.path, node.lineno, "defines routes outside a routes file.", "move the routes to this feature's routes.py.")


def wrong_import(module: Module, found: Import, package: Path) -> Problem | None:
    if len(module.parts) == 1 or not found.target or not (package / found.target[0]).is_dir():
        return None  # main.py may connect anything
    user, used = module.parts[0], found.target[0]
    file = module.parts[-1]
    part = found.target[1] if len(found.target) > 1 else ""
    if used == "database":
        if user not in NOT_FEATURES and file != "storage":
            return Problem("layout", module.path, found.line, "uses the database directly.", f"put the query in {user}/storage.py and call it from {user}/logic.py.")
    elif used == user:
        if file == "routes" and part == "storage":
            return Problem("layout", module.path, found.line, "routes uses storage directly.", f"call a function in {user}/logic.py instead.")
    elif used not in NOT_FEATURES and part not in OPEN_TO_OTHERS:
        what = f"{used}/{part}" if part and exists(package / used, part) else f"the inside of {used}/"
        return Problem("layout", module.path, found.line, f"uses {what}, which belongs to {used}.", f"use {used}/logic.py or {used}/shapes.py. Add a function to its logic if one is missing.")
    return None
