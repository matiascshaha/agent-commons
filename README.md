# agent-commons

Shared skills and MCP servers for every agent and product, whatever AI provider it runs on.

The commons follows [Agent Plugins 1.0](https://github.com/agentplugins/agent-plugins-spec),
an open, vendor-neutral standard for packaging skills and MCP servers. Codex reads it as is.
Claude Code reads its own files (`.claude-plugin/plugin.json`, `.mcp.json`), which are
generated from the standard ones by `vd commons build`. One catalog,
`.claude-plugin/marketplace.json`, is read by both Claude Code and Codex.

## What's in it

One plugin per job, kept small, in the same shape as Anthropic's
[official marketplace](https://github.com/anthropics/claude-plugins-official): each plugin is
named in kebab-case after what it does, a plugin with one skill names the skill after itself,
and each has its own README. An agent lists exactly the plugins it needs.

| Plugin | What it gives an agent |
| --- | --- |
| `requirements-doc` | Write or update a requirements doc in our structure. |
| `code-review` | Review a change and give a verdict the author can act on. |
| `code-standard` | One definition of good code: a short guide, a rubric for reviewers, checks a machine can run, and an example layout. |
| `testing` | Write and run tests, and report failures precisely. |
| `root-cause-analysis` | Find why something failed: what should happen, what happened, and the mechanism between them, concluding no more strongly than the evidence allows. |
| `incident-report` | Report an incident, see it diagnosed and fixed, and find which layer should have caught it. |
| `system-design` | Design the structure so a team can build in parallel without duplicated logic. |
| `first-principles` | Reason from the goal and constraints instead of the nearest pattern. Opt-in: recent models reason well on their own, and forcing a recipe can cost more without helping. |

There is no web plugin: the Claude Agent SDK and Claude Code have WebFetch and WebSearch built
in, and a department agent opts into them with `web: true` in its `soul.md`. Add an MCP server
here only for something the SDKs don't already do.

```
commons.yaml                      name and owner
.claude-plugin/marketplace.json   generated catalog
plugins/<plugin>/
  README.md                       what it does and when to use it
  plugin.json                     Agent Plugins manifest (edit this)
  skills/<skill>/SKILL.md         skills (edit these)
  mcp.json                        MCP servers (edit this)
  .claude-plugin/plugin.json      generated for Claude Code
  .mcp.json                       generated for Claude Code
```

## Using it

**Claude Code:**

```
/plugin marketplace add matiascshaha/agent-commons
/plugin install code-review@agent-commons
```

**Codex:** add this repo as a plugin marketplace, then install the plugins you want (Codex
reads the same catalog and the standard `plugin.json`).

**A virtual department:** in `project.yaml`:

```yaml
commons:
  url: github.com/matiascshaha/agent-commons
  ref: stable          # follow releases; or an exact commit to pin
  plugins: [code-review, testing]   # every agent gets these; an agent's soul.md adds more
```

`vd build` resolves that ref to one commit and bakes the plugins each agent uses into its
image, so deployed agents never fetch the commons; a local `vd run` fetches it at each task
start, read-only.

**Any other app:** clone the repo at a tag or commit and point your agent SDK at a plugin
folder (for example the Claude Agent SDK's `plugins` option).

## Changing it

1. Edit `plugin.json`, `skills/`, `mcp.json` or `README.md` in a plugin, or add a plugin
   folder for a new job rather than growing an existing plugin.
2. Run `vd commons build`, then `vd commons check`. The check fails if a generated file is
   stale, a plugin or skill breaks the standard, an MCP server is not pinned to an exact
   version, or something looks like a secret.
3. If you changed `code-standard`, run its tests: `uv run --no-project --with pytest pytest`.
   To check that a plugin still helps agents, run its evals ([evals/README.md](evals/README.md)).
4. Commit through a pull request.
5. Release: move the `stable` tag to the new commit (`git tag -f stable && git push -f origin stable`).
   Rollback: move it back.

Rules:

- **Pin every MCP server** to an exact version (`pkg==1.2.3`, `pkg@1.2.3`, or an image digest).
- **No secrets here, ever.** An MCP server that needs a credential gets it from the
  environment of the agent that runs it.
- **Plugin names are permanent.** Departments and installs refer to a plugin by name, so
  renaming one breaks them. Add a new plugin instead.
- **Agents only read this repo.** Give them read-only access.
