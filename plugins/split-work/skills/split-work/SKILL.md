---
name: split-work
description: Decide whether to split a task between agents, and hand over the pieces so that they fit together again. Use when you have a task and could give parts of it to other agents, before you start on it.
---

# Decide whether to split a task between agents

The aim is to finish sooner. Large pieces that can be built at the same time go to other agents, and
small work stays with you.

Every agent you add costs time before it saves any. You write its brief, it reads the project from the
start, and its change gets a review of its own. It can't see your conversation: it knows only what you
write to it, and you see only what it sends back.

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

### 2. Put small pieces together until each one is large

A piece is large enough when it would take you about 5 minutes or more. Signs of that:

- 500 to 1,000 lines of new code and tests, or more
- a part of the project that you haven't read yet
- tests or builds that take minutes to run

Ten small, similar pieces are not ten jobs. Example: to read the files of ten more banks, at about a
minute for each, use two or three agents with three to five banks each. One agent for each bank was
slower than one agent for all ten, and cost almost five times as much.

### 3. Split if all three are true

- **At least two large pieces are left.** Otherwise do it all yourself. That includes several small
  fixes, however many.
- **No piece waits for another.** Each piece's test can pass before the other pieces exist. Pieces are
  not independent if they change the same file, change the same database table, or affect the same
  test. Example: two agents edit different files, but both change what the home screen shows, so both
  can break the home screen test. Put such pieces together, or do them one after the other.
- **Each piece fits in a one-page brief.** If you would have to pass on most of what you have read so
  far, do that piece yourself.

If all three are true, split, even though it costs more. Start all the pieces at once, and no more of
them than there are free agents: a piece that waits for an agent saves no time. If agents are failing
from low memory or usage limits, don't add any.

### 4. If one piece needs another

Write down exactly what passes between them: function names, inputs, outputs and an example. Give both
agents that same text, and have each test against the example. If you can't write it yet, finish the
first piece before starting the second.

### 5. Give each piece to one agent

Include the goal, the files it may change, what to deliver, the test that must pass, and any text from
step 4. Ask for a short reply: what changed, the test result, and anything unfinished.

### 6. After combining the pieces, run the full test suite

Pieces that pass alone can fail together. The task is done only when the full suite passes.
