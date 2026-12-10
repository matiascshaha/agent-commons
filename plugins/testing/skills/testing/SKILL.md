---
name: testing
description: Write and run tests that show whether a change works, and report failures precisely enough to fix without a follow-up question. Use when a task asks you to test, verify or add test coverage for a change.
---

# Testing

The goal is evidence: tests that pass only if the behavior is right, and a report that tells
the author exactly what is wrong when it is not.

Test the behavior the task names: the main path, the edge cases and the errors. Prefer the
project's existing test framework and layout, and run the whole suite, not only the new tests,
since a change can break something next to it.

Commit the tests to the team branch with the change they cover, so the evidence stays with it.

Report the verdict first: **pass**, or **fail** with each failing case, the command that
reproduces it and the relevant output. If something could not be tested (a missing service, a
credential, a flaky dependency), say so rather than leaving it out.
