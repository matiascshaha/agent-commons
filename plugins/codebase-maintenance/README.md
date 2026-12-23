# codebase-maintenance

Do one recurring maintenance job on a whole repo's main branch: remove dead code, merge duplicated code, or report where the written rules and the code disagree. At most one small pull request per run.

## What it gives an agent

- Skill `codebase-maintenance`, with three jobs: `dead-code`, `duplicates` and `written-rules`.

## When to install it

An agent that a schedule starts. It works on any GitHub repo: it follows that repo's own rules and
checks, and keeps its record in one issue there, so the repo needs no setup.

## Putting it on a schedule

The skill does one run; something else has to start it. One way is a Claude Code
[scheduled task](https://code.claude.com/docs/en/routines) for the repo, one per job, with this prompt:

```
Read plugins/codebase-maintenance/skills/codebase-maintenance/SKILL.md in agent-commons and do its
dead-code job on <owner>/<repo>.
```

Give the task both repos, so it can also read the `code-standard` skill. Every night is a fair start: a run stops early when main has not changed
or its last pull request is still open. Start with one job, and add the next once most of its pull
requests get merged.

## Where it comes from

- Boris Cherny's team at Anthropic runs daily routines like these on its own apps. Over a few weeks
  they opened 388 pull requests, and people merged 180
  ([The Decoder](https://the-decoder.com/claude-code-now-runs-daily-maintenance-on-anthropics-software-with-a-46-percent-merge-rate/),
  Aug 2026). The jobs, and logging before removing uncertain code, come from there.
- [Building effective agent automations](https://claude.dev/blog/building-effective-agent-automations/)
  (Oct 2026): keep a bookmark instead of a time window, look again before reporting, and update the
  record only once the result is out.
