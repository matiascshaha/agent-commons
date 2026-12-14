"""Check a Python package against the code standard.

    python check.py [--layout api] [--allow RULE:PATH] PACKAGE

Prints each problem with its fix. Exits 0 when there are none, 1 when there are, 2 on bad usage.
Size is only a warning, because length alone does not make code hard to read: a warning is
printed and does not change the exit code. Exceptions are given on the command line and never
read from the project, so a change cannot excuse itself.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from any_package import check_loops, check_names, check_size
from api_layout import check_api
from problem import Problem
from source import python_files, read

RULES = ("names", "size", "loops", "layout", "syntax")
WARNINGS = {"size"}  # worth a look, never a reason to fail


def check(package: Path, layout: str | None = None) -> list[Problem]:
    modules, problems = read(package)
    problems += [*check_names(modules), *check_size(modules), *check_loops(modules, package)]
    if layout == "api":
        problems += check_api(modules, package)
    return sorted(set(problems), key=lambda p: (p.path, p.line, p.rule, p.message))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check a Python package against the code standard.")
    parser.add_argument("package", type=Path, help="the folder that holds the features")
    parser.add_argument("--layout", choices=["api"], help="also check the layout for this type of project")
    parser.add_argument("--allow", action="append", default=[], metavar="RULE:PATH", help="an agreed exception, for example size:old/report.py")
    args = parser.parse_args(argv)
    package = args.package.resolve()
    if not package.is_dir():
        parser.error(f"{args.package} is not a folder")
    if not any(python_files(package)):
        parser.error(f"{args.package} has no Python files to check")
    for allowed in args.allow:
        if allowed.partition(":")[0] not in RULES or not allowed.partition(":")[2]:
            parser.error(f"--allow {allowed}: use RULE:PATH, where RULE is one of {', '.join(RULES)}")

    found = check(package, args.layout)
    kept = [p for p in found if f"{p.rule}:{p.path}" not in args.allow]
    problems = [p for p in kept if p.rule not in WARNINGS]
    warnings = [p for p in kept if p.rule in WARNINGS]
    for problem in problems:
        print(problem)
    for warning in warnings:
        print(f"warning: {warning}")
    excused = len(found) - len(kept)
    print(f"{len(problems)} problem(s)" + (f", {len(warnings)} warning(s)" if warnings else "") + (f", {excused} allowed" if excused else ""))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
