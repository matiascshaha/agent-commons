# parallelize-agents

Decide whether to split a task between agents, and hand over the pieces so that they fit together again.

## What it gives an agent

- Skill `parallelize-agents`.

## When it is used

When an agent has a task and could give parts of it to other agents. It never stops to ask a person, so
agents that run on their own can have it too.

The rules come from what Anthropic has published about running agents in parallel, and from timed runs in
Virtual Department's evals (December 30, 2026, Opus 5.6). Its managers had this skill in the last column:

| | one agent | more agents, planned in full first | more agents, with this skill |
| --- | --- | --- | --- |
| ten small file formats | 13:09 and 15:37 | 15:35 (ten agents) | 7:06 to 9:02 in four runs (five agents, two formats each) |
| three large features | 15:31 and 15:37 | 12:16 | 7:06 to 9:39 in four runs |

So it is about twice as fast, for 1.2 to 2 times the price. The runs differ by minutes, mostly by how many pieces
a review sends back. "About 3 minutes" and "1,000 lines take 5 minutes" are estimates from these runs. All runs are in
[Virtual Department's evals](https://github.com/matiascshaha/virtual-agentic-departments/blob/main/evals/README.md).
The part about heavy reading has not been tested.
