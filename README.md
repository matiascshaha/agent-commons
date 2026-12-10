# agent-commons

Shared skills and MCP servers for every agent and product, whatever AI provider it runs on.

The commons follows [Agent Plugins 1.0](https://github.com/agentplugins/agent-plugins-spec),
an open, vendor-neutral standard for packaging skills and MCP servers. Codex reads it as is.
Claude Code reads its own files (`.claude-plugin/plugin.json`, `.mcp.json`), which are
generated from the standard ones by `vd commons build`. One catalog,
`.claude-plugin/marketplace.json`, is read by both Claude Code and Codex.

## What's in it

| Plugin | What it gives an agent |
| --- | --- |
| `core` | Know-how every agent gets, as skills it loads when a task calls for them. `requirements-doc`: write or update a requirements doc in our structure. `code-review`: review a change and give a verdict. `testing`: write and run tests and report failures precisely. `system-design`: design the structure so a team can build in parallel without duplicated logic. |
| `reasoning` | Opt-in reasoning recipes. `first-principles`: reason from the goal and constraints instead of the nearest pattern. Not loaded by default: recent models reason well on their own, and forcing a recipe can cost more without helping. |
| `web` | Read web pages as text, through the official MCP fetch server (`mcp-server-fetch`, pinned). Opt-in. |

```
commons.yaml                      name and owner
.claude-plugin/marketplace.json   generated catalog
plugins/<plugin>/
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
/plugin install core@agent-commons
```

**Codex:** add this repo as a plugin marketplace, then install `core` (Codex reads the same
catalog and the standard `plugin.json`).

**A virtual department:** in `project.yaml`:

```yaml
commons:
  url: github.com/matiascshaha/agent-commons
  ref: stable          # follow releases; or an exact commit to pin
  plugins: [core]      # every agent gets these; an agent's soul.md can add more
```

Agents fetch the commons at that ref when each task starts, read-only.

**Any other app:** clone the repo at a tag or commit and point your agent SDK at a plugin
folder (for example the Claude Agent SDK's `plugins` option).

## Changing it

1. Edit `plugin.json`, `skills/` or `mcp.json` in a plugin, or add a plugin folder.
2. Run `vd commons build`, then `vd commons check`. The check fails if a generated file is
   stale, a plugin or skill breaks the standard, an MCP server is not pinned to an exact
   version, or something looks like a secret.
3. Commit through a pull request.
4. Release: move the `stable` tag to the new commit (`git tag -f stable && git push -f origin stable`).
   Rollback: move it back.

Rules:

- **Pin every MCP server** to an exact version (`pkg==1.2.3`, `pkg@1.2.3`, or an image digest).
- **No secrets here, ever.** An MCP server that needs a credential gets it from the
  environment of the agent that runs it.
- **Agents only read this repo.** Give them read-only access.
