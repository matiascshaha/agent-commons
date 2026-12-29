# codebase-maintenance

Do one recurring maintenance job on a whole repo's main branch: remove dead code, merge duplicated code, or report where the written rules and the code disagree. At most one small pull request per run.

## What it gives an agent

- Skill `codebase-maintenance`, with three jobs: `dead-code`, `duplicates` and `written-rules`.

## When to install it

An agent that a schedule starts. It works on any GitHub repo: it follows that repo's own rules and
checks, and keeps its record in one issue there.

## Putting it on a schedule

The skill does one run. A GitHub workflow starts it: the logic is in this repo's
[codebase-maintenance.yml](../../.github/workflows/codebase-maintenance.yml), and each repo has a
short file that says when to run and which job.

1. Install the [Claude GitHub app](https://github.com/apps/claude) on the repo.
2. Run `claude setup-token`, and save the token as the repo's Actions secret
   `CLAUDE_CODE_OAUTH_TOKEN`. Runs use that person's Claude plan.
3. Add `.github/workflows/maintenance.yml` to the repo:

```yaml
name: Maintenance
on:
  schedule:
    - cron: "17 7 * * *" # every night, in UTC
  workflow_dispatch:
permissions:
  contents: read
  id-token: write
jobs:
  dead-code:
    uses: matiascshaha/agent-commons/.github/workflows/codebase-maintenance.yml@stable
    with:
      job: dead-code
      setup: pipx install uv # what the repo's own checks need; leave it out if nothing
    secrets:
      CLAUDE_CODE_OAUTH_TOKEN: ${{ secrets.CLAUDE_CODE_OAUTH_TOKEN }}
```

4. Protect the main branch, so a change can only get in through a pull request.
5. Start it by hand once, from the repo's Actions tab.

A run stops early when main has not changed or its last pull request is still open. Start with one
job, and add the next once most of its pull requests get merged. `@stable` follows this repo's
releases, so an improvement here reaches every repo without editing its file.

## Where it comes from

- Boris Cherny's team at Anthropic runs daily routines like these on its own apps. Over a few weeks
  they opened 388 pull requests, and people merged 180
  ([The Decoder](https://the-decoder.com/claude-code-now-runs-daily-maintenance-on-anthropics-software-with-a-46-percent-merge-rate/),
  Aug 2026). The jobs, and logging before removing uncertain code, come from there.
- [Building effective agent automations](https://claude.dev/blog/building-effective-agent-automations/)
  (Oct 2026): keep a bookmark instead of a time window, look again before reporting, and update the
  record only once the result is out.
