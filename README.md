# agent-commons

Shared skills for every agent and product, whatever AI provider it runs on. Each skill is a folder
with a `SKILL.md`, in the open [Agent Skills](https://agentskills.io) format.

## What's in it

One skill per job, kept small. Each is in `plugins/<name>/skills/<name>/`.

| Skill | What it gives an agent |
| --- | --- |
| `requirements-doc` | Write or update a requirements doc in our structure. |
| `code-review` | Review a change and give a verdict the author can act on. |
| `code-standard` | One definition of good code: a short guide, a rubric for reviewers, checks a machine can run, and an example layout. |
| `codebase-maintenance` | Keep a whole repo clean on a schedule: dead code, duplicated code, and docs that no longer match the code. |
| `test-plan` | List the cases that must be tested before the code is written. |
| `testing` | Write and run tests, and report failures precisely. |
| `root-cause-analysis` | Find why something failed: what should happen, what happened, and the mechanism between them, concluding no more strongly than the evidence allows. |
| `incident-report` | Report an incident, see it diagnosed and fixed, and find which layer should have caught it. |
| `eval-it` | Fix an agent, prompt or skill that is not working: show the problem with an eval, then improve against it. For sessions with a person, not for agents that run on their own: it waits for an OK before spending. |
| `slack` | Use Slack as the agent's own app: read the channels it is in, post there and message people. Also holds an MCP server. |
| `parallelize-agents` | Decide whether to split a task between agents, and hand over the pieces so that they fit together again. |
| `system-design` | Design the structure so a team can build in parallel without duplicated logic. |
| `first-principles` | Reason from the goal and constraints instead of the nearest pattern. Opt-in: recent models reason well on their own, and forcing a recipe can cost more without helping. |

## Using it

**A virtual department:** link the skill's folder in the agent's file. `stable` follows releases.

```yaml
skills:
  - https://github.com/matiascshaha/agent-commons/tree/stable/plugins/testing/skills/testing
```

`vd` saves the exact commit in the department's `vd.lock`, so a new release here changes nothing
there until someone runs `vd upgrade`.

**Claude Code:** the repo can also be installed as plugins, which is Claude Code's way of adding
skills from a repo.

```
/plugin marketplace add matiascshaha/agent-commons
/plugin install code-review@agent-commons
```

**Codex:** add this repo as a plugin marketplace, then install the plugins you want.

**Any other app:** copy the skill's folder at a tag or commit.

## The files around each skill

Departments read only the skill's folder. The other files are for installing in Claude Code and Codex:

```
.claude-plugin/marketplace.json   the list of everything in this repo
plugins/<name>/
  README.md                       what it does and when to use it
  skills/<name>/SKILL.md          the skill
  plugin.json                     name and description, for Codex
  .claude-plugin/plugin.json      the same, for Claude Code
  .mcp.json and server/           only in `slack`: the MCP server its skill uses, and how Claude Code starts it
```

## Changing it

1. Edit the skill's folder, or add a folder for a new job rather than growing an existing skill.
2. If you add a skill or change its description, update it in `plugin.json`,
   `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json` too. Then run `claude plugin validate .` to check them.
3. If you changed `code-standard`, run its tests: `uv run --no-project --with pytest pytest tests/test_code_standard.py`.
   If you changed the `slack` server, run its tests:
   `uv run --no-project --with pytest --with ./plugins/slack/server pytest tests/test_slack_plugin.py`.
   To check that a skill still helps agents, run its evals ([evals/README.md](evals/README.md)).
4. Commit through a pull request.
5. Release: move the `stable` tag to the new commit (`git tag -f stable && git push -f origin stable`).
   Rollback: move it back.

Rules:

- **No secrets here, ever.**
- **Skill names are permanent.** Departments and installs refer to a skill by its folder, so
  renaming one breaks them. Add a new skill instead.
- **Agents only read this repo.** Give them read-only access.
