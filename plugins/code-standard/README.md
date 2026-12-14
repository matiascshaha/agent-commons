# code-standard

One definition of good code, the same for every project and every session, so no agent works
from its own idea of best practice. Only the owner of this repo changes it.

## What it gives an agent

- Skill `code-standard`: the written rules, for what needs judgment.
- `layouts/`: where files go, for each type of project. So far: a Python API.
- `checks/check.py`: a script for what a machine can decide. It covers Python and needs only
  Python 3.10 or newer.

## When it is used

When an agent writes, moves or reviews code.

## Running the checks

From `skills/code-standard/`:

```
python checks/check.py path/to/package                # any Python package
python checks/check.py --layout api path/to/api       # also the API layout
python checks/check.py --allow size:old/report.py path/to/package
```

It prints each problem with its fix and exits 1 if there are any. Exceptions are part of the
command, not a comment or a file in the project, so a change cannot excuse itself. Run it from
CI or from whoever accepts the change, not only from the author's side.

The size limits (400 lines a file, 50 a function) are starting points, not proven numbers.
