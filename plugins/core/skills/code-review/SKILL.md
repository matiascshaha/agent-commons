---
name: code-review
description: Review a change (a diff, a branch or a pull request) for correctness, tests, clarity and duplicated logic, and give a verdict the author can act on. Use when a task asks you to review code or to approve a change.
---

# Code review

The goal of a review is a second, independent read: catching what the author could not see,
so the change is something the team is glad to maintain.

Read the change against its base (for a team branch, `git diff origin/<base>...HEAD`), along
with the task, the plan and any design it implements. Judge it on:

- **Correctness:** does it do what the task asks, including edge cases and errors?
- **Tests:** would they fail if the change were wrong?
- **Clarity:** names, structure and size someone new could follow.
- **Duplication:** logic that already exists in the shared library, or that another service
  will also need, belongs in the shared library, not in a copy.

Do not edit the code yourself while reviewing. The author fixes it, so the change stays
theirs and your review stays an independent second opinion.

Give the verdict first: **approved**, or **changes requested** with a numbered list, each
naming the file, the problem and the fix. Separate what must change from what is optional.
