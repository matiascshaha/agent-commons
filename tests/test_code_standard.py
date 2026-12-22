"""The code-standard checks: what they catch, and what they must leave alone.

Run with: uv run --no-project --with pytest pytest
"""

import subprocess
import sys
from pathlib import Path

import pytest

CHECKS = Path(__file__).parents[1] / "plugins/code-standard/skills/code-standard/checks"

GOOD_API = {
    "main.py": "from fastapi import FastAPI, APIRouter\nfrom api.chat import routes\nfrom api.database import connection\n",
    "config.py": "URL = ''\n",
    "chat/routes.py": "from fastapi import APIRouter\nfrom . import logic\nfrom .shapes import Message\n",
    "chat/logic.py": "import email\nfrom . import storage\nfrom api.characters.logic import get_character\nfrom ..characters import shapes\n",
    "chat/storage.py": "from api.database.connection import session\n",
    "chat/shapes.py": "class Message: ...\n",
    "characters/logic.py": "from . import storage\n",
    "characters/storage.py": "from ..database import connection\n",
    "characters/shapes.py": "from ..shared.money import Money\n",
    "database/connection.py": "session = None\n",
    "shared/money.py": "class Money: ...\n",
}


@pytest.fixture
def run(tmp_path):
    def run(files: dict[str, str], *options: str, package: str = "api"):
        root = tmp_path / package
        for name, text in files.items():
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
        result = subprocess.run([sys.executable, CHECKS / "check.py", *options, root], capture_output=True, text=True)
        return result.returncode, result.stdout + result.stderr

    return run


def test_a_good_api_passes(run):
    assert run(GOOD_API, "--layout", "api") == (0, "0 problem(s)\n")


@pytest.mark.parametrize(
    ("file", "text", "expected"),
    [
        ("chat/routes.py", "from . import storage\n", "chat/routes.py:1: [layout] routes uses storage directly"),
        ("chat/routes.py", "from .storage import save\n", "chat/routes.py:1: [layout] routes uses storage directly"),
        ("chat/logic.py", "\nfrom api.characters.storage import load\n", "chat/logic.py:2: [layout] uses characters/storage"),
        ("chat/logic.py", "from ..characters import storage\n", "chat/logic.py:1: [layout] uses characters/storage"),
        ("chat/logic.py", "import api.characters.storage\n", "chat/logic.py:1: [layout] uses characters/storage"),
        ("chat/logic.py", "from characters.storage import load\n", "chat/logic.py:1: [layout] uses characters/storage"),
        ("chat/logic.py", "def f():\n    from ..database import connection\n", "chat/logic.py:2: [layout] uses the database directly"),
        ("chat/logic.py", "from fastapi import APIRouter\n", "chat/logic.py:1: [layout] defines routes outside"),
        ("payments.py", "", "payments.py:1: [layout] belongs to no feature"),
        ("characters/logic.py", "from ..chat.logic import send\n", "[loops] characters -> chat -> characters"),
    ],
)
def test_the_api_layout_is_enforced(run, file, text, expected):
    code, output = run({**GOOD_API, file: text}, "--layout", "api")
    assert code == 1
    assert expected in output
    assert output.endswith("1 problem(s)\n")
    assert "Fix: " in output


@pytest.mark.parametrize("name", ["utils.py", "chat/Helpers.py", "common/money.py"])
def test_vague_names_are_found(run, name):
    code, output = run({name: ""})
    assert code == 1
    assert "[names]" in output


def test_a_vague_folder_is_reported_once(run):
    assert "1 problem(s)" in run({"common/a.py": "", "common/b.py": ""})[1]


def test_size_is_a_warning_not_a_failure(run):
    at_limit = "def f():\n" + "    x = 1\n" * 49
    assert run({"a.py": at_limit}) == (0, "0 problem(s)\n")
    code, output = run({"a.py": at_limit + "    x = 1\n"})
    assert code == 0
    assert "warning: a.py:1: [size] `f` is 51 lines." in output
    assert output.endswith("0 problem(s), 1 warning(s)\n")
    assert run({"a.py": "x = 1\n" * 400}) == (0, "0 problem(s)\n")
    assert "warning: a.py:1: [size] 401 lines." in run({"a.py": "x = 1\n" * 401})[1]


def test_a_warning_does_not_hide_a_problem(run):
    code, output = run({"utils.py": "x = 1\n" * 401})
    assert code == 1
    assert output.endswith("1 problem(s), 1 warning(s)\n")


def test_a_longer_loop_is_reported_once(run):
    files = {"a/x.py": "from ..b import y\n", "b/y.py": "from ..c import z\n", "c/z.py": "from ..a import x\n"}
    code, output = run(files)
    assert code == 1
    assert "a -> b -> c -> a" in output
    assert "1 problem(s)" in output


def test_the_standard_library_is_not_mistaken_for_a_feature(run):
    files = {"__init__.py": "", "email/send.py": "from ..people import find\n", "people/find.py": "import email\n"}
    assert run(files)[0] == 0


def test_tests_and_migrations_are_skipped(run):
    assert run({"a.py": "", "tests/utils.py": "", "database/migrations/helpers.py": ""})[0] == 0


def test_an_exception_comes_from_the_command_only(run):
    files = {"utils.py": "# code-standard: allow names\n"}
    assert run(files)[0] == 1
    assert run(files, "--allow", "names:utils.py") == (0, "0 problem(s), 1 allowed\n")
    assert run(files, "--allow", "loops:utils.py")[0] == 1


def test_unreadable_code_is_a_problem_not_a_crash(run):
    code, output = run({"a.py": "def (:\n"})
    assert code == 1
    assert "a.py:1: [syntax]" in output


@pytest.mark.parametrize("options", [["--allow", "nonsense"], ["--allow", "sizes:a.py"], ["--layout", "website"]])
def test_bad_usage_is_an_error(run, options):
    assert run({"a.py": ""}, *options)[0] == 2


def test_a_folder_without_python_is_an_error_not_a_pass(run):
    code, output = run({"readme.txt": ""})
    assert code == 2
    assert "no Python files" in output


def test_the_example_api_follows_the_standard():
    result = subprocess.run([sys.executable, CHECKS / "check.py", "--layout", "api", CHECKS.parent / "examples/api"], capture_output=True, text=True)
    assert (result.returncode, result.stdout) == (0, "0 problem(s)\n")


def test_the_checks_follow_the_standard():
    result = subprocess.run([sys.executable, CHECKS / "check.py", CHECKS], capture_output=True, text=True)
    assert (result.returncode, result.stdout) == (0, "0 problem(s)\n")


@pytest.fixture
def change(tmp_path):
    """Commits the first files in a repo, writes the second ones over them, and checks only what is new."""
    repo = tmp_path / "shop"

    def write(files: dict[str, str]) -> None:
        for name, text in files.items():
            path = repo / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)

    def git(*args: str) -> None:
        subprocess.run(["git", "-c", "user.name=x", "-c", "user.email=x@x.invalid", *args], cwd=repo, check=True, capture_output=True)

    def change(before: dict[str, str], after: dict[str, str], commit: str = "HEAD"):
        write({"readme.txt": "shop", **before})
        git("init", "-q")
        git("add", "-A")
        git("commit", "-qm", "before")
        write(after)
        result = subprocess.run([sys.executable, CHECKS / "check.py", "--since", commit, repo], capture_output=True, text=True)
        status = subprocess.run(["git", "status", "--porcelain", "-uall"], cwd=repo, capture_output=True, text=True).stdout
        assert sorted(line[3:] for line in status.splitlines()) == sorted(after), "it leaves the repo as it was"
        return result.returncode, result.stdout + result.stderr

    return change


MESSY = {
    "shop/__init__.py": "",
    "shop/utils.py": "from shop.orders import storage\n",
    "shop/orders/logic.py": "from shop.utils import clean\n",
}


def test_old_problems_are_listed_and_do_not_fail(change):
    code, output = change(MESSY, {"shop/orders/refunds.py": "from shop import utils\n", "shop/utils.py": "\n\n" + MESSY["shop/utils.py"]})
    assert code == 0
    assert "old: shop/utils.py:1: [names]" in output
    assert "orders -> utils -> orders" in output
    assert output.endswith("0 new problem(s), 2 old\n")


@pytest.mark.parametrize(
    ("files", "expected"),
    [
        ({"shop/helpers.py": ""}, "shop/helpers.py:1: [names]"),
        ({"scripts/common.py": ""}, "scripts/common.py:1: [names]"),
        ({"shop/people/a.py": "from shop.orders import logic\n", "shop/orders/b.py": "from shop.people import a\n"}, "orders -> people -> orders"),
    ],
)
def test_a_new_problem_fails_next_to_old_ones(change, files, expected):
    code, output = change(MESSY, files)
    assert code == 1
    assert expected in output
    assert output.endswith("1 new problem(s), 2 old\n")


def test_a_new_loop_between_two_old_ones_is_found(change):
    old = {"a/x.py": "import c.x\n", "c/x.py": "import a.x\n", "b/x.py": "import d.x\n", "d/x.py": "import b.x\n"}
    code, output = change(old, {"a/y.py": "import b.x\n", "b/y.py": "import a.x\n"})
    assert code == 1
    assert "[loops] a -> b -> a" in output
    assert output.endswith("1 new problem(s), 2 old\n")


def test_breaking_one_old_loop_does_not_blame_the_change_for_another(change):
    old = {"a/x.py": "import b.x\n", "b/x.py": "import a.x\nimport c.x\n", "c/x.py": "import a.x\n"}
    code, output = change(old, {"b/x.py": "import c.x\n"})
    assert code == 0
    assert output.endswith("0 new problem(s), 1 old\n")


def test_a_long_file_that_grows_is_not_a_new_warning(change):
    assert change({"a.py": "x = 1\n" * 450}, {"a.py": "x = 1\n" * 460}) == (0, "0 new problem(s), 0 old\n")


def test_code_this_python_cannot_read_is_only_a_warning_in_a_repo(change):
    code, output = change({}, {"a.py": "def (:\n", "b.py": "\0"})
    assert code == 0
    assert "warning: a.py:1: [syntax]" in output and "warning: b.py:1: [syntax]" in output


def test_a_repo_without_python_has_nothing_to_find(change):
    assert change({}, {"index.js": ""}) == (0, "no Python files to check\n")


def test_a_commit_that_does_not_exist_is_an_error(change):
    code, output = change({}, {"a.py": ""}, commit="nowhere")
    assert code == 2
    assert "cannot compare" in output


def test_a_link_to_nothing_is_skipped(change, tmp_path):
    (tmp_path / "shop").mkdir()
    (tmp_path / "shop" / "gone.py").symlink_to("nowhere.py")
    assert change({"a.py": ""}, {"a.py": "x = 1\n"}) == (0, "0 new problem(s), 0 old\n")
