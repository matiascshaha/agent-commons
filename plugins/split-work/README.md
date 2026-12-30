# split-work

Decide whether to split a task between agents, and hand over the pieces so that they fit together again.

## What it gives an agent

- Skill `split-work`.

## When it is used

When an agent has a task and could give parts of it to other agents. It never stops to ask a person, so
agents that run on their own can have it too.

The rules come from what Anthropic has published about running agents in parallel. The limits "two
pieces" and "one page" do not: they are a starting point, to be tested.
