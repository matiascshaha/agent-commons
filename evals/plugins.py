"""Evals for the commons' plugins, run with Inspect AI (evals/README.md).

Each task folder in evals/tasks/ holds a task.yaml (the request, the plugin it tests, and its
graders), the app the agent starts from, the hidden tests, and a reference solution. One trial:

1. Inspect starts a fresh sandbox (evals/Dockerfile), and the task's app becomes a git repo in it.
2. A solver works the task: Claude Code with the plugin, Claude Code without it, the reference
   solution (`oracle`), or nothing (`noop`). Claude Code runs on an API key through Inspect, or
   on your own Claude plan with `-T plan=true`.
3. The graders check the app, and Inspect throws the sandbox away.

    inspect eval evals/plugins.py -T agent=oracle --model mockllm/model   # every task must pass, $0
    inspect eval evals/plugins.py -T agent=noop --model mockllm/model     # every task must fail, $0
    inspect eval evals/plugins.py -T plugin=true --model anthropic/claude-opus-5-5    # with the plugin
    inspect eval evals/plugins.py -T plugin=false --model anthropic/claude-opus-5-5   # without it
    inspect eval evals/plugins.py -T plan=true -T plugin=true --model mockllm/model    # on your Claude plan
"""

from __future__ import annotations

import json
import os
import shlex
from pathlib import Path

import yaml
from inspect_ai import Epochs, Task, task
from inspect_ai.agent import as_solver
from inspect_ai.dataset import MemoryDataset, Sample
from inspect_ai.log import transcript
from inspect_ai.scorer import Score, Target, mean, scorer
from inspect_ai.solver import Generate, Solver, TaskState, solver
from inspect_ai.util import sandbox
from inspect_swe import cached_agent_binaries, claude_code, download_agent_binary

HERE = Path(__file__).parent
TASKS = HERE / "tasks"
PLUGINS = HERE.parent / "plugins"
APP = "/work/app"  # where the agent works
CHECKOUT = "/tmp/grade"  # a copy of the app the graders work on
CLAUDE = "/home/agent/.local/bin/claude"  # where plan runs put Claude Code


@task
def plugins(
    agent: str = "claude",
    plugin: bool = True,
    trials: int = 3,
    tasks: str | None = None,
    plan: bool = False,
    claude_model: str = "claude-opus-5-5",
    minutes: int = 20,
) -> Task:
    """agent: claude, oracle or noop. plugin: whether Claude Code has the task's plugin.
    trials: attempts per task. tasks: comma-separated task ids. plan, claude_model, minutes:
    see claude_on_plan."""
    if plan and agent == "claude" and not os.environ.get("CLAUDE_CODE_OAUTH_TOKEN"):
        raise ValueError("plan=true needs CLAUDE_CODE_OAUTH_TOKEN; `claude setup-token` creates one (evals/README.md)")
    run = (lambda: claude_on_plan(plugin, claude_model, minutes)) if plan else (lambda: claude(plugin))
    solvers = {"claude": run, "oracle": oracle, "noop": noop}
    if agent not in solvers:
        raise ValueError(f"agent must be one of {', '.join(solvers)}")
    return Task(
        dataset=MemoryDataset(load_tasks(tasks.split(",") if tasks else None)),
        solver=[setup(), solvers[agent]()],
        scorer=graders(),
        sandbox=("docker", str(HERE / "compose.yaml")),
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
def claude_on_plan(plugin: bool, model: str, minutes: int) -> Solver:
    """Claude Code in the app, signed in to your own Claude plan with CLAUDE_CODE_OAUTH_TOKEN.

    It calls Anthropic directly, not through Inspect, so Inspect sees no model calls: the log gets
    Claude Code's own transcript, tokens and cost instead. The plugin goes where Claude Code finds
    a project's skills, `.claude/skills/` in the app.
    """

    async def solve(state: TaskState, generate: Generate) -> TaskState:
        if plugin:
            for skill in skills_of(state.metadata["spec"]["plugin"]):
                for path in skill.rglob("*"):
                    if path.is_file() and "__pycache__" not in path.parts:
                        await sandbox().write_file(f"{APP}/.claude/skills/{skill.name}/{path.relative_to(skill)}", path.read_bytes())
        await install_claude()
        # `timeout` ends a run that takes too long but keeps what it printed; stdin from
        # /dev/null, or Claude Code waits for input.
        command = (
            f"cd {APP} && timeout {minutes * 60} {CLAUDE} -p {shlex.quote(state.input_text)} --model {shlex.quote(model)} "
            "--dangerously-skip-permissions --output-format stream-json --verbose < /dev/null"
        )
        token = os.environ["CLAUDE_CODE_OAUTH_TOKEN"]
        result = await sandbox().exec(["bash", "-lc", command], env={"CLAUDE_CODE_OAUTH_TOKEN": token}, timeout=minutes * 60 + 60)
        record_claude_run(state, result.stdout, result.stderr)
        return state

    return solve


async def install_claude() -> None:
    """Copy the Claude Code that Inspect downloads for the sandbox's platform into the sandbox."""
    machine = await must("uname -m")
    platform = "linux-arm64" if machine in ("aarch64", "arm64") else "linux-x64"

    def cached() -> list[Path]:
        return [Path(b.path) for b in cached_agent_binaries("claude_code", quiet=True) if Path(b.path).name.endswith(platform)]

    if not cached():
        download_agent_binary("claude_code", "stable", platform)
    await sandbox().write_file(CLAUDE, cached()[0].read_bytes())
    await must(f"chmod +x {CLAUDE}")


def record_claude_run(state: TaskState, stdout: str, stderr: str) -> None:
    """Put Claude Code's transcript in the log, and its tokens and cost in the sample's metadata."""
    events = []
    for line in stdout.splitlines():
        try:
            events.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    final = next((e for e in reversed(events) if e.get("type") == "result"), {})
    if final.get("is_error"):
        outcome = f"error: {final.get('result')}"
    else:
        outcome = final.get("subtype", "no result (timed out or crashed)")
    state.metadata["claude"] = {
        "outcome": outcome,
        "turns": final.get("num_turns"),
        "cost_usd": final.get("total_cost_usd"),
        "usage": final.get("usage"),
    }
    transcript().info(json.dumps(state.metadata["claude"], indent=2), source="Claude Code result")
    transcript().info(stdout[-20000:] + (f"\n\nstderr:\n{stderr[-5000:]}" if stderr else ""), source="Claude Code transcript (last 20 kB)")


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


async def structure(grader: dict, state: TaskState, folder: Path):
    """The checks in structure_checks.py, on what changed since the task started."""
    await sandbox().write_file("/tmp/structure_checks.py", (HERE / "structure_checks.py").read_text())
    scope = " ".join(shlex.quote(glob) for glob in grader["scope"])
    output = await must(f"cd {CHECKOUT} && python /tmp/structure_checks.py --start {state.metadata['start']} --scope {scope}")
    for name, result in json.loads(output).items():
        yield name, result["ok"], result["note"]


GRADERS = {"state_check": state_check, "static_analysis": static_analysis, "deterministic_tests": deterministic_tests, "structure": structure}
