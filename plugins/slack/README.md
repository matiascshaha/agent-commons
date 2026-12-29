# slack

Lets an agent use Slack as its own app: it reads the channels it was added to, posts there and
messages people. It acts as the app, with the app's bot token.

Slack's [official plugin](https://docs.slack.dev/ai/slack-skills-plugin/) signs in as a person instead, so an
agent's messages would come from that person. Use that one for an assistant that works in your name.

## What it gives an agent

- **An MCP server** (`server/`) with three tools: `list_conversations`, `read_conversation` and `send_message`.
- **Skill `slack`:** when to read, when to post, and what to leave alone.

## Setting it up

The Slack app needs these bot scopes: `chat:write`, `channels:read`, `channels:history`, `groups:read`,
`groups:history`, `im:read`, `im:history` and `users:read`. Add the app to a channel with `/invite`. Set
`SLACK_BOT_TOKEN` to its bot token (`xoxb-...`) where the agent runs.

**Claude Code:** install the plugin.

```
/plugin marketplace add matiascshaha/agent-commons
/plugin install slack@agent-commons
```

**A virtual department:** in the agent's file, with a full commit of this repo in place of `<commit>`:

```yaml
skills:
  - https://github.com/matiascshaha/agent-commons/tree/main/plugins/slack/skills/slack
mcp_servers:
  slack:
    command: uvx
    args: [--from, "git+https://github.com/matiascshaha/agent-commons@<commit>#subdirectory=plugins/slack/server", slack-tools]
    env: {SLACK_BOT_TOKEN: "${SLACK_BOT_TOKEN}"}
```

## What it can reach

- The channels the app is in, and people who have a direct message open with it. It cannot search Slack.
- An agent that has a shell can read the token, and with it do everything the app may do.
- Whoever can give the agent work can have it read those channels.
