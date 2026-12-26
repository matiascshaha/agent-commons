# eval-it

Fix an agent, prompt or skill that is not working as expected: build an eval that shows the
problem, then improve against it.

## What it gives an agent

- Skill `eval-it`. It follows the build-eval and hillclimb guides of the `claude-api` skill, which
  comes with Claude Code.

## When to install it

For sessions with a person: it stops to show them the eval and waits for their OK before it spends
on more runs. Do not give it to agents that run on their own, such as those in a virtual department:
they would stop and wait for an answer.
