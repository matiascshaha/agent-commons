---
name: incident-report
description: Report an incident (a merged change that broke something every check before merging should have caught), see it diagnosed and fixed, and find which layer should have caught it. Use when you notice that something on the main branch or in production stopped working, or when a change is reverted or fixed because it broke something.
---

# Incident report

An incident is a change that passed every check before merging and then broke
something. Each one shows a check that is missing or weak. Recording them, and the
rate at which they happen, is how a team knows that merging faster isn't costing
quality, and how it learns which check to improve.

Handling an incident has four parts: report it, diagnose it, fix it, and review
which layer should have caught it. Reporting comes first and needs no diagnosis.

## 1. Report

**Report it when** you notice that something on the main branch, or in a released
version, worked before and doesn't now; when a merged change is reverted because
it broke something; or when you are asked to fix a bug that a merged change
brought in.

**It is not an incident when** the failure is on a branch that hasn't merged (that
is ordinary work), when the expected behavior changed on purpose, or when a test is
known to be flaky and nothing else broke.

**Report as soon as you notice.** Don't wait until you know the cause. First look
for an existing report of the same symptom or the same cause, and add what you
found to it instead of opening another.

A report says:

- **What broke:** the observed behavior in plain words, what should happen
  instead, and where that expectation comes from.
- **How to see it:** the exact command, test, request or steps that show it, with
  the output. Make it copyable.
- **When and where:** when it was first noticed, and the environment, version or
  commit.
- **Impact:** who or what is affected, and whether it is still happening.
- **Suspected cause:** only with evidence, and labeled as a suspicion. Name the
  pull request or commit if you know it.

File it where the project tracks incidents, such as an issue with an `incident`
label or the project's incident form. Leave secrets and real user data out.
Describe what happened, not who did it: the question is which check let it
through.

If it is still causing harm and a safe way to stop it exists, such as turning off
a flag or reverting the change, say so in the report, and take that step only if
you are allowed to.

## 2. Diagnose

Use the `root-cause-analysis` skill. For an incident, the diagnosis must also
name the change that brought the bug in:

1. Write a check that fails now: a command or test that shows the broken behavior.
2. Find the last version where it passed.
3. Narrow it to one change between the two: run the check across the commits in
   between (for example with `git bisect run`) when it is reliable, or read the
   history and blame of the lines involved when it isn't.
4. Name the commit and the pull request it came from, and how sure you are.

Add the diagnosis to the incident report.

## 3. Fix

Revert when the change can be undone cleanly and the right fix isn't clear yet.
Fix forward when the fix is small and clear. Either way, the fix goes through the
normal review, and it includes the check from step 2 as a test, so this bug can't
come back unnoticed. Link the fix to the incident.

## 4. Review: which layer should have caught it

Ask about the system, not the person: which check before merging should have
caught this, and what didn't it have in front of it? Go through the layers in
the order a change meets them, and pick the earliest one that reasonably could
have caught it:

| Layer | Ask | Follow-up when it should have caught it |
| --- | --- | --- |
| The author's own checks | Did the plan run the tests, build or behavior check that would have shown it? | Add that check to the project's instructions, so authors run it. |
| Tests | Was there a test for this behavior? | Add the missing test. |
| CI checks and lint rules | Could a machine have caught it without judgment? | Add the check or rule. |
| Automated review | Could a reviewer reading the diff against the repo have seen it? | Add the change as a case to the reviewer's eval, and fix what the reviewer was missing. |
| Project instructions | Did the author or reviewer lack a rule or fact? | Add it to CLAUDE.md, REVIEW.md or a skill. |
| A person's review | Was this the kind of risk that should have had a person? | Move such changes to a tier that needs one. |
| None | Could it only show in real use? | Improve how fast it is noticed and undone instead. |

Give the reason for the layer you chose. Propose the follow-up as a normal change,
reviewed like any other. Recording an incident doesn't authorize changing the
checks themselves.

## 5. Close

The incident report ends with the cause, the fix, the layer and the follow-up,
linked. Close it when the fix and the follow-up have merged, or when someone has
decided, with a reason, that no follow-up is needed.
