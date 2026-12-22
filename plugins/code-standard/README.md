# code-standard

One definition of good code, the same for every project and every session, so no agent works
from its own idea of best practice. Only the owner of this repo changes it.

## What it gives an agent

- **A guide** (`SKILL.md`): the owner's opinions on where code goes and what it is called, and
  the mistakes agents keep making. It is short on purpose. It leaves out what a model already
  does well.
- **Checks** (`checks/check.py`): a script for what a machine can decide. It covers Python and
  needs only Python 3.10 or newer.
- **An example** (`examples/`): a small real project for each type of layout. So far: a
  Python API.
- **A page on command-line tools** (`cli.md`).

## When it is used

When an agent writes, moves or reviews code. It works best loaded at the start of every coding
task, because an agent does not reliably pick up a skill on its own.

## Running the checks

From `skills/code-standard/`:

```
python checks/check.py path/to/package                # any Python package
python checks/check.py --layout api path/to/api       # also the API layout
python checks/check.py --allow names:old/utils.py path/to/package
python checks/check.py --since origin/main path/to/repo   # only what is new since main
```

**In a repo that already has problems, use `--since`.** It checks every Python file in the repo, and fails only for
problems the repo did not have at that commit. Old ones are listed and never fail, so a change is not held up by a
mess it did not make. It does not check the API layout.

It prints each problem with its fix and exits 1 if there are any, 2 on bad usage. Vague names, features
reaching into each other and loops are problems. Size is only a warning (a file over 400 lines,
a function over 50), because no size limit is known to make code easier to read.

Exceptions are part of the command, not a comment or a file in the project, so a change cannot
excuse itself. Run it from CI or from whoever accepts the change, not only from the author's
side.
