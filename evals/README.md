# Evals

Tests for the plugins: does an agent do better work with a plugin than without it? Each task is
run twice, by Claude Code with the plugin and by Claude Code without it, and the same graders
score both. They use the same task format and framework as the virtual department's evals
([Inspect AI](https://inspect.aisi.org.uk/)), with one agent in place of the department.

## How a trial runs

1. Inspect starts a fresh sandbox from `compose.yaml` and `Dockerfile`, copies in the task's app,
   and makes it a git repo with one commit.
2. A solver works the task:
   - `claude`: Claude Code in the app, given the request. With `-T plugin=true` the task's
     plugin is installed as skills, and Claude Code decides when to read them, as it would for
     anyone who installed the plugin. With `-T plugin=false` it has none.
   - `oracle`: the task's reference solution.
   - `noop`: does nothing.
3. The graders check the app, and the sandbox is thrown away. Nothing carries over between trials.

## Running

Once, from the repo root, make a virtual environment and install what the evals need:

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r evals/requirements.txt

Then open Docker Desktop, and run:

    inspect eval evals/plugins.py -T agent=oracle --model mockllm/model   # every task must pass, $0
    inspect eval evals/plugins.py -T agent=noop --model mockllm/model     # every task must fail, $0

Run both after adding or changing a task: if the reference solution fails, the task or a grader
is broken; if doing nothing passes, a grader can be passed without doing the work. Inspect
starts and removes the sandboxes itself; it needs Docker Desktop to be running.

The real comparison runs Claude Code twice, with the plugin and without it. It runs on an API
key or on your own Claude plan.

### With an API key

Put `ANTHROPIC_API_KEY` in the environment, from wherever you keep it. With the key in the
macOS Keychain, stored once with `security add-generic-password -a "$USER" -s anthropic-api-key -w`
(it asks for the key without showing it):

    export ANTHROPIC_API_KEY=$(security find-generic-password -s anthropic-api-key -w)
    inspect eval evals/plugins.py -T plugin=true --model anthropic/claude-opus-5-5    # with the plugin
    inspect eval evals/plugins.py -T plugin=false --model anthropic/claude-opus-5-5   # without it

`--model` is the model Claude Code runs on. The key stays on your machine: Claude Code's calls
go through Inspect's agent bridge, a proxy in the sandbox, which is also how every call ends up
in the log with tokens and timing.

### With your own Claude plan

For your own experiments, Claude Code can run on your paid Claude plan instead. Create a token
once with `claude setup-token`, which needs the Claude Code command line
([setup](https://code.claude.com/docs/en/setup)): it opens the browser to sign in, then prints
the token. Store it; the second command asks for the token without showing it:

    claude setup-token
    security add-generic-password -a "$USER" -s claude-plan-token -w

Then:

    export CLAUDE_CODE_OAUTH_TOKEN=$(security find-generic-password -s claude-plan-token -w)
    inspect eval evals/plugins.py -T plan=true -T plugin=true --model mockllm/model    # with the plugin
    inspect eval evals/plugins.py -T plan=true -T plugin=false --model mockllm/model   # without it

`mockllm/model` is only there because Inspect wants a model; nothing calls it. What is
different from a run with an API key:
- **It uses up your plan's limits**, the same ones Claude Code uses.
- **The token is inside the sandbox**, where Claude Code can read it. Use it only on tasks you trust.
- **Inspect sees no model calls.** The log has Claude Code's own transcript instead, and each
  sample's metadata has its turns, tokens and cost (an estimate at API prices).
- `-T claude_model=...` picks the model (default `claude-opus-5-5`), and `-T minutes=...` how long
  one run may take (default 20).

### The results

`inspect view` opens the scores and transcripts in your browser. Logs go to `logs/`.

Options: `-T trials=5` sets the attempts per task (default 3), and `-T tasks=add-wishlist` runs
only some tasks. The results show each grader's mean, pass@k (at least one of the k trials
passed) and pass^k (all k passed). Compare the two runs grader by grader.

## A task

Each task is a folder in `tasks/`:

    task.yaml        the request, word for word, the plugin it tests, and its graders
    repo/            the app the agent starts from
    hidden/          tests the graders add after the run; the agent never sees them
    solution/        the reference solution: files laid over the app

Graders in `task.yaml`:

| type | checks |
| --- | --- |
| `state_check` | `changed`: whether the agent changed the app at all |
| `static_analysis` | commands that must pass in the app, for example `ruff check .` |
| `deterministic_tests` | `required` hidden tests must pass; `keep_passing` runs the app's own tests. A hidden test can also read the code, to check how it is built (the `_structure` files) |
| `structure` | the checks in [structure_checks.py](structure_checks.py), on what changed since the start; `scope` lists the files the task may change |

The `structure` checks, each scored on its own:

| check | fails when the change |
| --- | --- |
| `names` | adds a file or folder named `utils`, `helpers`, `misc`, `common`, `stuff` or the like |
| `feature_files` | adds a file in an API feature that isn't `routes`, `logic`, `storage` or `shapes`, or a file at the top that belongs to no feature |
| `sql_in_storage` | adds SQL in an API package outside a `storage.py` |
| `ask_the_owner` | has a feature read another feature's tables or use its `storage.py`, instead of asking its `logic.py` |
| `services_apart` | has one service import another, where shared code belongs in the shared library |
| `no_copies` | makes a second copy of a function body (3 statements or more) |
| `in_scope` | changes a file outside the task's `scope` |

Each grader scores 1 or 0, and `all` is 1 only when every grader passes. Graders check the
result, not the steps the agent took. Everything a grader checks is either stated in the request
or is what the plugin under test says to do: whether the agent follows the plugin without being
told is what a task measures.

## The tasks

All five test `code-standard` and start from the same small bookshop app (an API, a worker and
a shared library). Each has a shortcut that works and fails only the hidden `_structure` test.

| task | suite | what it measures |
| --- | --- | --- |
| `add-wishlist` | regression | New code follows the project's current pattern, which `docs/architecture.md` describes, not the old one most nearby code uses. |
| `add-wishlist-no-record` | capability | The same, with no `docs/architecture.md`: only the plugin says where SQL goes. |
| `add-amount-to-reminder` | regression | A rule two services need is written once, in the shared library. The request says it must stay in step with the API. |
| `add-amount-to-reminder-unstated` | capability | The same, without that hint: only the plugin says it. |
| `add-orders-export` | regression | An addition goes where its name leads: not into `utils.py`, with no second copy of a rule. |

Regression tasks are ones an agent already passes without the plugin; the plugin must not make
it worse. Capability tasks are where the plugin should make the difference.

## Not done yet

- **No run through this harness with a real model yet.** The first comparison (December 2026,
  three runs per arm, outside Inspect, with the agent told to read the guide) found:
  regression tasks 9 of 9 with and without the plugin; capability tasks 6 of 6 with, 0 of 6
  without; about 4% more tokens with it.
- **The reviewer rubric (`review.md`) is untested.** A task for it would give a reviewer a
  change and grade its verdict.
- **AI judge questions**, for judgment calls a script can't make, are written down in
  [judge_questions.md](judge_questions.md) but not used: each must first agree with the owner's
  own grades on real runs.
- **`ask_the_owner` is stricter than the earlier runs.** All 20 earlier wishlist and export runs,
  with the plugin and without, read another feature's tables, so they would fail it.
