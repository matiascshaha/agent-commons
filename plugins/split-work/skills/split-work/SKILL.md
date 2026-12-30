---
name: split-work
description: Decide whether to split a task between agents, and hand over the pieces so that they fit together again. Use when you have a task and could give parts of it to other agents, before you start on it.
---

# Decide whether to split a task between agents

The aim is to finish sooner. Four facts decide when splitting does that:

- **One agent does one thing at a time.** More work at once needs more agents.
- **Only independent work overlaps.** The job takes at least as long as its longest chain of steps that
  wait for each other.
- **Every handover costs time, however small the piece is.** You write a brief, the agent reads the
  project from the start, and its change gets a review of its own. It can't see your conversation: it
  knows only what you write to it, and you see only what it sends back.
- **You are one agent too.** Every agent you add reports to you, so a few large pieces beat many small ones.

So split when the time you save is clearly more than the time that handing over costs.

## Hand off heavy reading, even if there is only one piece

Do this when both are true:

- The job means reading a lot that you won't need again, such as many files, long logs or web pages.
- You can write down the exact question, and the answer fits in a few paragraphs.

Ask for the answer plus the file names and line numbers behind it, so you can check it.

Don't hand it off if you will edit those files yourself or need their details in later steps. Read
them yourself.

## Split work that changes code

### 1. List the pieces

For each one, write down:

- what it produces, such as "the login API endpoint"
- the files it will change
- the command or test that proves it works
- what it needs from another piece

### 2. Make the pieces independent, few and large

- Pieces are not independent if they change the same file, change the same database table, or affect the
  same test. Example: two agents edit different files, but both change what the home screen shows, so
  both can break the home screen test. Put such pieces together.
- If one piece needs another, see whether step 4 lets both start now.
- Put small pieces together until there are no more of them than free agents. A piece that waits for an
  agent saves no time.
- Each piece must fit in a one-page brief. If you would have to pass on most of what you have read so
  far, do that piece yourself.

### 3. Split if it saves more time than it costs

Estimate how long you would need to build each piece. As a rough guide, 1,000 lines of new code and
tests take about 5 minutes, and slow tests or code that you haven't read yet add to that.

- **Time saved** = all pieces added together, minus the longest one.
- **Time it costs** = about 5 minutes for the whole split.

| The work | Saved | What to do |
| --- | --- | --- |
| three features of 10 minutes each | 20 minutes | split |
| ten file formats of about 1 minute each, for three agents | 5 to 6 minutes | do it yourself, as it saves almost nothing |
| five small fixes | 1 to 2 minutes | do it yourself |

When it does save time, split, even though it costs more money, and start all the pieces at once. If
agents are failing from low memory or usage limits, don't add any.

### 4. If one piece needs another

Write down exactly what passes between them: function names, inputs, outputs and an example. Give both
agents that same text, and have each test against the example. If you can't write it yet, finish the
first piece before starting the second.

### 5. Give each piece to one agent

Include the goal, the files it may change, what to deliver, the test that must pass, and any text from
step 4. Ask for a short reply: what changed, the test result, and anything unfinished.

### 6. After combining the pieces, run the full test suite

Pieces that pass alone can fail together. The task is done only when the full suite passes.
