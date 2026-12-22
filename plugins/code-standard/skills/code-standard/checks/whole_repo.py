from __future__ import annotations

import os
import re
import subprocess
import tempfile
from collections import Counter
from collections.abc import Iterator
from dataclasses import replace
from pathlib import Path

from any_package import Uses, check_names, check_size, dependencies, find_loops, loop_problem, shortest_loop
from problem import Problem
from source import Module, read


class GitError(Exception):
    pass


def compare(repo: Path, commit: str) -> tuple[list[Problem], list[Problem]]:
    """The problems the repo has now: first the ones it did not have at the commit, then the ones it did."""
    with tempfile.TemporaryDirectory() as folder:
        before = Path(folder) / repo.name
        copy_python_files(repo, commit, before)
        problems_before, uses_before = check_repo(before)
    problems, uses = check_repo(repo)
    known = Counter(map(same_problem, problems_before))
    new, old = [], []
    for problem in problems:
        key = same_problem(problem)
        (old if known[key] else new).append(problem)
        known[key] -= known[key] > 0
    for folder, uses_now in uses.items():
        added, kept = split(uses_now, uses_before.get(folder, {}))
        new += in_folder(folder, loops_through(added, uses_now))
        old += in_folder(folder, find_loops(kept))
    return in_order(new), in_order(old)


def same_problem(problem: Problem) -> tuple[str, str, str]:
    return problem.rule, problem.path, re.sub(r"\d+ lines", "", problem.message)


def check_repo(repo: Path) -> tuple[list[Problem], dict[str, Uses]]:
    modules, problems = read(repo)
    problems += [*check_names(modules), *check_size(modules)]
    uses = {"": dependencies(modules, repo)}
    for package in top_packages(modules):
        inside, _ = read(repo / package)
        uses[package] = dependencies(inside, repo / package)
    return problems, uses


def top_packages(modules: list[Module]) -> Iterator[str]:
    folders = {m.parts[:-1] for m in modules if m.parts[-1] == "__init__"}
    for folder in sorted(folders):
        if folder and folder[:-1] not in folders:
            yield "/".join(folder)


def split(uses: Uses, before: Uses) -> tuple[Uses, Uses]:
    added: Uses = {}
    kept: Uses = {}
    for user, all_used in uses.items():
        for used, place in all_used.items():
            (kept if used in before.get(user, {}) else added).setdefault(user, {})[used] = place
    return added, kept


def loops_through(added: Uses, uses: Uses) -> Iterator[Problem]:
    reported = set()
    for user in sorted(added):
        for used, place in sorted(added[user].items()):
            loop = shortest_loop(uses | {user: {used: place}}, user)
            if loop and frozenset(loop) not in reported:
                reported.add(frozenset(loop))
                yield loop_problem(uses, loop)


def in_folder(folder: str, problems: Iterator[Problem]) -> list[Problem]:
    return [replace(p, path=f"{folder}/{p.path}") if folder else p for p in problems]


def in_order(problems: list[Problem]) -> list[Problem]:
    return sorted(set(problems), key=lambda p: (p.path, p.line, p.rule, p.message))


def copy_python_files(repo: Path, commit: str, to: Path) -> None:
    to.mkdir()
    index = {"GIT_INDEX_FILE": str(to.parent / "index")}
    if git(repo, index, "rev-parse", "--show-prefix").strip():
        raise GitError("it is not the top folder of its git repo")
    git(repo, index, "read-tree", commit)
    names = git(repo, index, "ls-files", "-z", "--", "*.py")
    git(repo, index, "checkout-index", "-z", "--stdin", f"--prefix={to}/", given=names)


def git(repo: Path, env: dict[str, str], *args: str, given: bytes = b"") -> bytes:
    done = subprocess.run(["git", "-c", "core.hooksPath=/dev/null", *args], cwd=repo, env=os.environ | env, input=given, capture_output=True)
    if done.returncode:
        raise GitError(done.stderr.decode(errors="replace").strip())
    return done.stdout
