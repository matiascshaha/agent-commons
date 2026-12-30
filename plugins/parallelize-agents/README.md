# parallelize-agents

Decide whether to split a task between agents, and hand over the pieces so that they fit together again.

## What it gives an agent

- Skill `parallelize-agents`.

## When it is used

When an agent has a task and could give parts of it to other agents. It never stops to ask a person, so
agents that run on their own can have it too.

The rules come from what Anthropic has published about running agents in parallel, and from timed runs in
Virtual Department's evals (December 30, 2026, Opus 5.6, one run of each, so small differences can be luck):

| | one agent | more agents, planned in full first | more agents, started within a minute |
| --- | --- | --- | --- |
| ten small file formats | 13:09 | 15:35 (ten agents) | 6:45 and 8:04 (five agents, two formats each) |
| three large features | 15:31 | 12:16 | 8:35 and 6:45 |

The slower of the two ten-format runs is where a new rule reached only three of the five agents.
"About 3 minutes" and "1,000 lines take 5 minutes" are estimates from these runs. Those runs had most of
this advice in the managers' own instructions, not in this skill.
