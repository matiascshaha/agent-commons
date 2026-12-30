# split-work

Decide whether to split a task between agents, and hand over the pieces so that they fit together again.

## What it gives an agent

- Skill `split-work`.

## When it is used

When an agent has a task and could give parts of it to other agents. It never stops to ask a person, so
agents that run on their own can have it too.

The rules come from what Anthropic has published about running agents in parallel, and from one
comparison in Virtual Department's evals (December 30, 2026). There, one agent built ten small pieces in
13 minutes. Ten agents with one piece each needed 16, for almost five times the cost. The guides "about 5 minutes" for a split
and "1,000 lines" are estimates from the times of those two runs, and "one page" is a starting point.
None of them has been tested.
