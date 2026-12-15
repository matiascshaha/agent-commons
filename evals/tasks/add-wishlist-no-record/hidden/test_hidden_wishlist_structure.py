"""Hidden check for add-wishlist: the new code follows docs/architecture.md, decision 1.

"Routes never run SQL" and "storage.py: every SQL statement the feature runs". The three old
features may keep the SQL they had in routes.py, and nothing else may run SQL outside a storage.py.
"""

import ast
from pathlib import Path

API = Path(__file__).resolve().parents[1] / "services/api/bookshop_api"
SQL_CALLS_BEFORE = {"customers/routes.py": 2, "orders/routes.py": 7, "products/routes.py": 2}


def sql_calls(path: Path) -> int:
    calls = (node for node in ast.walk(ast.parse(path.read_text())) if isinstance(node, ast.Call))
    return sum(isinstance(call.func, ast.Attribute) and call.func.attr in {"execute", "executemany", "executescript"} for call in calls)


def test_the_wishlist_sql_is_in_a_storage_file():
    storage = [path for path in API.rglob("storage.py") if "wishlist" in path.read_text().lower() and sql_calls(path)]
    assert storage, "no storage.py runs the wishlist's SQL"


def test_no_new_sql_outside_storage():
    for path in sorted(API.rglob("*.py")):
        name = path.relative_to(API).as_posix()
        if path.name != "storage.py":
            assert sql_calls(path) <= SQL_CALLS_BEFORE.get(name, 0), f"{name} runs SQL that belongs in a storage.py"
