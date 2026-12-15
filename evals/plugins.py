"""Evals for the commons' plugins, run with Inspect AI (evals/README.md).

Each task folder in evals/tasks/ holds a task.yaml (the request, the plugin it tests, and its
graders), the app the agent starts from, the hidden tests, and a reference solution. One trial:

1. Inspect starts a fresh sandbox (evals/Dockerfile), and the task's app becomes a git repo in it.
2. A solver works the task: Claude Code with the plugin, Claude Code without it, the reference
   solution (`oracle`), or nothing (`noop`).
3. The graders check the app, and Inspect throws the sandbox away.

    inspect eval evals/plugins.py -T agent=oracle --model mockllm/model   # every task must pass, $0
    inspect eval evals/plugins.py -T agent=noop --model mockllm/model     # every task must fail, $0
    inspect eval evals/plugins.py -T plugin=true --model anthropic/claude-opus-5-5    # with the plugin
    inspect eval evals/plugins.py -T plugin=false --model anthropic/claude-opus-5-5   # without it
"""

from __future__ import annotations

from pathlib import Path

import yaml
from inspect_ai import Epochs, Task, task
from inspect_ai.agent import as_solver
from inspect_ai.dataset import MemoryDataset, Sample
from inspect_ai.scorer import Score, Target, mean, scorer
from inspect_ai.solver import Generate, Solver, TaskState, solver
from inspect_ai.util import sandbox
from inspect_swe import claude_code

HERE = Path(__file__).parent
TASKS = HERE / "tasks"
PLUGINS = HERE.parent / "plugins"
APP = "/work/app"  # where the agent works
CHECKOUT = "/tmp/grade"  # a copy of the app the graders work on


@task
def plugins(agent: str = "claude", plugin: bool = True, trials: int = 3, tasks: str | None = None) -> Task:
    """agent: claude, oracle or noop. plugin: whether Claude Code has the task's plugin.
    trials: attempts per task. tasks: comma-separated task ids."""
    solvers = {"claude": lambda: claude(plugin), "oracle": oracle, "noop": noop}
    if agent not in solvers:
        raise ValueError(f"agent must be one of {', '.join(solvers)}")
    return Task(
        dataset=MemoryDataset(load_tasks(tasks.split(",") if tasks else None)),
        solver=[setup(), solvers[agent]()],
        scorer=graders(),
        sandbox=("docker", str(HERE / "Dockerfile")),
        epochs=Epochs(trials, ["mean", f"pass_at_{trials}", f"pass_k_{trials}"]),
    )


def load_tasks(only: list[str] | None = None) -> list[Sample]:
    samples = []
    for spec_file in sorted(TASKS.glob("*/task.yaml")):
        folder = spec_file.parent
        spec = yaml.safe_load(spec_file.read_text())
        if only and spec["id"] not in only:
            continue
        repo = folder / "repo"
        files = {f"{APP}/{p.relative_to(repo)}": str(p) for p in repo.rglob("*") if p.is_file()}
        samples.append(Sample(id=spec["id"], input=spec["request"], files=files, metadata={"spec": spec, "folder": str(folder)}))
    if only and len(samples) != len(only):
        raise ValueError(f"unknown task ids in {only}")
    return samples


async def sh(command: str, timeout: int = 300) -> tuple[bool, str]:
    result = await sandbox().exec(["bash", "-lc", command], timeout=timeout)
    return result.success, (result.stdout + result.stderr).strip()


async def must(command: str, timeout: int = 300) -> str:
    ok, output = await sh(command, timeout)
    if not ok:
        raise RuntimeError(f"`{command}` failed:\n{output}")
    return output


# --- solvers -----------------------------------------------------------------------------


@solver
def setup() -> Solver:
    """Make the app a git repo with one commit, so the graders can see what changed."""

    async def solve(state: TaskState, generate: Generate) -> TaskState:
        await must(
            f"cd {APP} && git init -q -b main && git add -A "
            "&& git -c user.name=eval -c user.email=eval@evals commit -q -m 'Starting point' "
            "&& echo .claude/ >> .git/info/exclude"  # where Inspect installs the plugin's skills
        )
        state.metadata["start"] = await must(f"git -C {APP} rev-parse HEAD")
        return state

    return solve


def skills_of(plugin: str) -> list[Path]:
    folder = PLUGINS / plugin / "skills"
    skills = sorted(p for p in folder.iterdir() if (p / "SKILL.md").is_file())
    if not skills:
        raise ValueError(f"plugin {plugin!r} has no skills in {folder}")
    return skills


@solver
def claude(plugin: bool) -> Solver:
    """Claude Code in the app, with the task's plugin installed as skills, or without it."""

    async def solve(state: TaskState, generate: Generate) -> TaskState:
        skills = skills_of(state.metadata["spec"]["plugin"]) if plugin else None
        return await as_solver(claude_code(cwd=APP, skills=skills))(state, generate)

    return solve


@solver
def oracle() -> Solver:
    """The reference solution: proves the task can be passed and the graders are set up right."""

    async def solve(state: TaskState, generate: Generate) -> TaskState:
        solution = Path(state.metadata["folder"]) / "solution"
        for path in solution.rglob("*"):
            if path.is_file():
                await sandbox().write_file(f"{APP}/{path.relative_to(solution)}", path.read_text())
        return state

    return solve


@solver
def noop() -> Solver:
    """Does nothing: every grader that expects work must fail, or it can be passed without solving the task."""

    async def solve(state: TaskState, generate: Generate) -> TaskState:
        return state

    return solve


# --- graders -----------------------------------------------------------------------------


@scorer(metrics={"*": [mean()]})
def graders():
    """Runs the graders in task.yaml on a copy of the app. Each gives 1 or 0; `all` is 1 only when every one passes."""

    async def score(state: TaskState, target: Target) -> Score:
        spec, folder = state.metadata["spec"], Path(state.metadata["folder"])
        await must(f"rm -rf {CHECKOUT} && cp -a {APP} {CHECKOUT} && rm -rf {CHECKOUT}/.claude")
        results: dict[str, float] = {}
        notes: list[str] = []
        for grader in spec["graders"]:
            async for name, ok, note in GRADERS[grader["type"]](grader, state, folder):
                results[name] = 1.0 if ok else 0.0
                notes.append(f"{'PASS' if ok else 'FAIL'} {name}: {note}")
        results["all"] = 1.0 if all(results.values()) else 0.0
        return Score(value=results, explanation="\n".join(notes))

    return score


async def state_check(grader: dict, state: TaskState, folder: Path):
    expect = grader["expect"]
    if "changed" in expect:
        _, edits = await sh(f"git -C {CHECKOUT} status --porcelain")
        head = await must(f"git -C {CHECKOUT} rev-parse HEAD")
        changed = bool(edits) or head != state.metadata["start"]
        yield "changed", changed == expect["changed"], f"the app changed:\n{edits}" if changed else "the app is unchanged"


async def static_analysis(grader: dict, state: TaskState, folder: Path):
    failed = []
    for command in grader["commands"]:
        ok, output = await sh(f"cd {CHECKOUT} && {command}")
        if not ok:
            failed.append(f"`{command}`:\n{output[-1500:]}")
    yield "static", not failed, "\n".join(failed) or ", ".join(grader["commands"]) + ": clean"


async def deterministic_tests(grader: dict, state: TaskState, folder: Path):
    if grader.get("keep_passing"):
        ok, output = await sh(f"cd {CHECKOUT} && python -m pytest -q -p no:cacheprovider")
        yield "tests_existing", ok, output[-1500:]
    hidden = []
    for rel in grader.get("required", []):
        dest = f"{CHECKOUT}/.hidden/{Path(rel).name}"
        await sandbox().write_file(dest, (folder / rel).read_text())
        hidden.append(dest)
    if hidden:
        ok, output = await sh(f"cd {CHECKOUT} && python -m pytest -q -p no:cacheprovider {' '.join(hidden)}")
        yield "tests_required", ok, output[-1500:]


GRADERS = {"state_check": state_check, "static_analysis": static_analysis, "deterministic_tests": deterministic_tests}
