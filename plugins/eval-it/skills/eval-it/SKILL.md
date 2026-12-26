---
name: eval-it
description: Use when an agent, prompt or skill is not working as expected, or when the user says "eval it". Builds an eval that shows the problem, then improves against it.
---

# Eval it

For sessions with a person. Not for agents that run on their own.

Something built on AI is not working. Do not patch the prompt and hope. Show the problem with an eval first, then fix it against that eval.

1. **Say what is wrong.** Write one line for what was expected and one for what happened. Take them from the user's message, the conversation and the logs. Ask only if you cannot tell which system or which behavior is meant.
2. **Build the eval.** Use the claude-api skill and follow its build-eval guide. Include the real case that went wrong, a few different ones, and cases that already work, so a fix cannot break them. Use fixed checks wherever a rule can decide, and an LLM rubric only for what needs judgment.
3. **Prove that it catches the problem.** Run it on the system as it is now. If the bad behavior passes, the eval is wrong: fix the eval first.
4. **Show the user, briefly.** Give the cases, how they are scored, the score now, and what a round of improvement would cost. Wait for their OK before spending on more runs.
5. **Improve.** Follow the claude-api skill's hillclimb guide: one change at a time, with some cases held back to test the final version.
6. **Report.** Give the score before and after, what changed, and what still fails. Never loosen a check to make it pass.
7. **Keep the eval** in the project, so the problem cannot come back unnoticed.

Keep messages to the user short and in plain words.
