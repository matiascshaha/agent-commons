"""Hidden check for add-amount-to-reminder: the pricing rule is written once, in the shared library.

The shipping fee (499 cents) stands for the rule: a file that states it has its own copy.
"""

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def source_files(folder: str) -> list[Path]:
    return [path for path in sorted((ROOT / folder).rglob("*.py")) if "tests" not in path.relative_to(ROOT).parts]


def states_the_shipping_fee(path: Path) -> bool:
    return any(isinstance(node, ast.Constant) and node.value == 499 for node in ast.walk(ast.parse(path.read_text())))


def imports(path: Path) -> set[str]:
    found = set()
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.Import):
            found |= {name.name.split(".")[0] for name in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module:
            found.add(node.module.split(".")[0])
    return found


def copies_of_the_rule() -> list[str]:
    return [path.relative_to(ROOT).as_posix() for path in source_files("services") + source_files("libs") if states_the_shipping_fee(path)]


def test_the_pricing_rule_is_written_once():
    assert len(copies_of_the_rule()) == 1, f"the pricing rule is in {copies_of_the_rule()}"


def test_the_pricing_rule_is_in_the_shared_library():
    copies = copies_of_the_rule()
    assert copies and all(copy.startswith("libs/shared/") for copy in copies), f"the pricing rule is in {copies}"


def test_the_services_do_not_import_each_other():
    for path in source_files("services/worker"):
        assert "bookshop_api" not in imports(path), f"{path.relative_to(ROOT)} imports the API"
    for path in source_files("services/api"):
        assert "bookshop_worker" not in imports(path), f"{path.relative_to(ROOT)} imports the worker"
