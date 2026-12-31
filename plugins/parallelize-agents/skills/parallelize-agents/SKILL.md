---
name: parallelize-agents
description: Decide whether to split a task between agents, and hand over the pieces so that they are done sooner and fit together again. Use when you have a task and could give parts of it to other agents, before you plan it or start on it.
---

# Parallelize agents

The aim is to finish sooner. Four facts decide when splitting does that:

- **One agent does one thing at a time.** More work at once needs more agents.
- **Only independent work overlaps.** The job takes at least as long as its longest piece, or its longest
  chain of pieces that wait for each other.
- **Every handover costs time, however small the piece is.** The agent reads the project from the start,
  and its change gets a review of its own. It can't see your conversation: it knows only what you write to it.
- **While you prepare, nobody builds.** Every minute before the first agent starts is added to the total.

So split when the time you save is clearly more than the time that handing over costs, also when it
costs more money.

## 1. Decide, within a minute

Read only what shows you the pieces: the request, the project's instructions and its list of files. Leave
the pages that one agent will read anyway to that agent.

**List the pieces,** with the files that each one changes and roughly how long you would need to build it
yourself. 1,000 lines of new code and tests take about 5 minutes. Slow tests add to that.

**Make them independent.** Pieces that change the same file or the same database table, or affect the same
test, are one piece. Example: two agents edit different files, but both change what the home screen shows,
so both can break the home screen test.

**Make them few, and about equally long.** Put small pieces together until there are no more of them than
free agents, because a piece that waits for an agent saves no time. The longest one decides when you are done,
so don't let one agent have twice as much as the others.

**Compare:**

- Time saved = all pieces added together, minus the longest one.
- Time it costs = about 3 minutes for the whole split.

| The work | Saved | What to do |
| --- | --- | --- |
| four report pages of 6 minutes each | 18 minutes | split, one agent for each |
| twelve small import checks of 1 minute each, four free agents | 9 minutes | split, three checks for each agent |
| two screens of 4 minutes each | 4 minutes | do it yourself, as it saves almost nothing |
| a dozen wording changes | under a minute | do it yourself |

If agents are failing from low memory or usage limits, don't add any.

## 2. Get all agents going at once

Settle first only what an agent would build wrongly without it: who owns which files, and what the pieces must
do the same way. Then start all of them together, within your first two minutes. Do the rest while they build,
such as the list of test cases or the documentation, and send them what concerns them.

Give each agent:

- the goal and why it matters
- where it says how the result should behave
- the files it may change, which no other agent changes
- what proves that it works, such as a command or a test

Ask for what the request asks for and nothing stricter. A rule that you take back later is built twice.

**If one piece needs another,** write down exactly what passes between them: function names, inputs, outputs and
an example. Give both agents that same text, and have each test against the example. If you can't write it yet,
finish the first piece before you start the second.

## 3. While they build

**When you decide something new, tell every agent whose piece it could concern,** not only the one that asked. A
piece that breaks a rule its agent never heard of has to be done again.

Don't build or check the same things as they do.

## 4. When the pieces are together

Run the full test suite, because pieces that pass alone can fail together. The task is done only when it passes.
Change something now only if it fails or if something that was asked for is missing, all in one change. Polishing
at this point keeps everybody waiting.

## Hand off heavy reading, even if there is only one piece

Do this when both are true:

- The job means reading a lot that you won't need again, such as many files, long logs or web pages.
- You can write down the exact question, and the answer fits in a few paragraphs.

Ask for the answer plus the file names and line numbers behind it, so you can check it.

Don't hand it off if you will edit those files yourself or need their details in later steps. Read
them yourself.
