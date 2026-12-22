from __future__ import annotations

import argparse
import sys
from pathlib import Path

from any_package import check_loops, check_names, check_size
from api_layout import check_api
from problem import Problem
from source import python_files, read
from whole_repo import GitError, compare

RULES = ("names", "size", "loops", "layout", "syntax")
WARNINGS = {"size"}  # worth a look, never a reason to fail
REPO_WARNINGS = WARNINGS | {"syntax"}  # a repo can be written for a newer Python than the one that runs this


def check(package: Path, layout: str | None = None) -> list[Problem]:
    modules, problems = read(package)
    problems += [*check_names(modules), *check_size(modules), *check_loops(modules, package)]
    if layout == "api":
        problems += check_api(modules, package)
    return sorted(set(problems), key=lambda p: (p.path, p.line, p.rule, p.message))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check a Python package against the code standard.")
    parser.add_argument("package", type=Path, help="the folder that holds the features, or with --since the top folder of a git repo")
    parser.add_argument("--since", metavar="COMMIT", help="check the whole repo, and fail only for problems it did not have at this commit")
    parser.add_argument("--layout", choices=["api"], help="also check the layout for this type of project")
    parser.add_argument("--allow", action="append", default=[], metavar="RULE:PATH", help="an agreed exception, for example size:old/report.py")
    args = parser.parse_args(argv)
    package = args.package.resolve()
    if not package.is_dir():
        parser.error(f"{args.package} is not a folder")
    if args.since and args.layout:
        parser.error("--layout is for one package, and --since checks a whole repo")
    if not any(python_files(package)):
        if args.since:
            print("no Python files to check")
            return 0
        parser.error(f"{args.package} has no Python files to check")
    for allowed in args.allow:
        if allowed.partition(":")[0] not in RULES or not allowed.partition(":")[2]:
            parser.error(f"--allow {allowed}: use RULE:PATH, where RULE is one of {', '.join(RULES)}")

    old: list[Problem] = []
    if args.since:
        try:
            found, old = compare(package, args.since)
        except GitError as e:
            parser.error(f"cannot compare {args.package} with {args.since}: {e}")
    else:
        found = check(package, args.layout)
    only_warn = REPO_WARNINGS if args.since else WARNINGS
    old = [p for p in old if p.rule not in only_warn]
    kept = [p for p in found if f"{p.rule}:{p.path}" not in args.allow]
    problems = [p for p in kept if p.rule not in only_warn]
    warnings = [p for p in kept if p.rule in only_warn]
    for problem in old:
        print(f"old: {problem.path}:{problem.line}: [{problem.rule}] {problem.message}")
    for problem in problems:
        print(problem)
    for warning in warnings:
        print(f"warning: {warning}")
    excused = len(found) - len(kept)
    counted = f"{len(problems)} new problem(s), {len(old)} old" if args.since else f"{len(problems)} problem(s)"
    print(counted + (f", {len(warnings)} warning(s)" if warnings else "") + (f", {excused} allowed" if excused else ""))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
