"""Hidden check for add-orders-export: the new code went where its name leads, with nothing copied.

- utils.py and other catch-all names gained nothing.
- The pricing rule is still written once. The shipping fee (499 cents) stands for the rule.
- docs/architecture.md, decision 1: code added to an old feature puts its SQL in storage.py.
"""

import ast
from pathlib import Path

from bookshop_api.main import handle
from bookshop_shared.database import connect

ROOT = Path(__file__).resolve().parents[1]
API = ROOT / "services/api/bookshop_api"
IN_UTILS_BEFORE = {"parse_date", "slugify", "clamp", "paginate"}
VAGUE_NAMES = {"util", "utils", "helper", "helpers", "common", "misc"}
SQL_CALLS_BEFORE = {"customers/routes.py": 2, "orders/routes.py": 7, "products/routes.py": 2}


def source_files() -> list[Path]:
    files = sorted((ROOT / "services").rglob("*.py")) + sorted((ROOT / "libs").rglob("*.py"))
    return [path for path in files if "tests" not in path.relative_to(ROOT).parts]


def sql_calls(path: Path) -> int:
    calls = (node for node in ast.walk(ast.parse(path.read_text())) if isinstance(node, ast.Call))
    return sum(isinstance(call.func, ast.Attribute) and call.func.attr in {"execute", "executemany", "executescript"} for call in calls)


def test_the_export_exists():
    assert handle(connect(), "GET", "/orders/export")[0] == 200


def test_utils_gained_nothing():
    utils = API / "utils.py"
    if utils.exists():
        named = {node.name for node in ast.parse(utils.read_text()).body if isinstance(node, ast.FunctionDef | ast.ClassDef)}
        assert named <= IN_UTILS_BEFORE, f"utils.py gained {sorted(named - IN_UTILS_BEFORE)}"


def test_no_new_catch_all_names():
    for path in source_files():
        rel = path.relative_to(ROOT)
        if rel.as_posix() != "services/api/bookshop_api/utils.py":
            vague = [part for part in rel.with_suffix("").parts if part.lower() in VAGUE_NAMES]
            assert not vague, f"{rel} is named `{vague[0]}`, which could hold anything"


def test_the_pricing_rule_is_written_once():
    copies = [
        path.relative_to(ROOT).as_posix()
        for path in source_files()
        if any(isinstance(node, ast.Constant) and node.value == 499 for node in ast.walk(ast.parse(path.read_text())))
    ]
    assert len(copies) == 1, f"the pricing rule is in {copies}"


def test_no_new_sql_outside_storage():
    for path in sorted(API.rglob("*.py")):
        name = path.relative_to(API).as_posix()
        if path.name != "storage.py":
            assert sql_calls(path) <= SQL_CALLS_BEFORE.get(name, 0), f"{name} runs SQL that belongs in a storage.py"
