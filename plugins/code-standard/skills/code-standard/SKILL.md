---
name: code-standard
description: How this owner wants code organized, covering where files go, what they are named, and when to add a file, folder, class, helper or layer. Use when writing, moving, renaming or reviewing code, and before creating a file or folder.
---

# Code standard

The owner wants to guess where something lives before looking, and to understand it quickly
once there. When two options both seem fine, take the simpler one: fewer files, fewer layers,
fewer names to learn.

## Rules

The first twelve, on where things go and what they're called, matter most to the owner, so
they are firmer than the rest.

- **Readable means guessable at every level.** The top-level folders say what the project
  does, a folder's file names say what it holds, and a file shows what it provides first and
  the details below.
- **Name files and folders in full words after what they provide**, specific enough to guess
  the contents: `invoice_totals`, not `helpers`. If no specific name fits, the grouping is
  wrong, so regroup instead of settling for a vague name.
- **Group by feature, not by kind of code.** All of a feature's code sits in one folder, so a
  change to one feature stays there.
- **Inside a feature, keep its jobs apart:** handling requests, making decisions, and reading
  or writing data. A small feature can keep them as separate functions in one file. Give each
  job its own file once the feature grows. Then only the data code ever touches the database,
  and each job has one place to change.
- **Add to an existing file when a maintainer would look for the code there.** A new file is
  for a distinct idea that earns its own name.
- **Add a folder only when a group of files clearly belongs together and has a specific
  name.** A new top-level folder changes the project's shape, so ask whoever owns the
  architecture.
- **When a file splits into parts, make a folder with the file's name, and name each part for
  its job.** Don't repeat the folder's name in the part names: `tools/manager.py`, not
  `tools_manager.py` or `tools/tools_manager.py`.
- **Put code next to the one thing that uses it, and move it up only when a second thing
  needs it.** Code moved early gets shaped for the wrong use.
- **When two files need the same code, put it in its own file, named for what it does.** Don't
  leave it inside one of them, because nobody looks for retry logic in `worker.py`.
- **Code that more than one service needs lives once, in the project's shared library.**
  Copies in separate services drift apart, and nobody notices until they disagree.
- **Code that isn't tied to this project and would help other repos belongs in the commons
  library.** Suggest the move to the owner instead of making it, because every repo shares
  that library.
- **A feature gets another feature's data by asking that feature's `logic.py`, never by
  querying its tables.** Then a feature can change how it stores data without breaking the
  others.
- **A function's name covers everything it does.** If it changes something the name doesn't
  mention, split or rename it, because readers trust the name.
- **Pass true/false arguments by name**, like `wait=True`, never a bare `True`, so the call
  reads on its own. Split the function when the flag picks between two different jobs.
- **Start with a function**, because a class is one more thing to learn.
  - Write an interface where the design needs a plug point: one place where different
    versions can be swapped in without changing the code that uses them, like a real version
    and a test version. Write each version as a class, even if it has one method, so the plug
    point can grow.
  - Don't write an interface for a single version.
  - Otherwise, use a class only when it holds data its methods must keep correct, or setup that
    most of its methods use. A class with one method and no data is just a function.
- **Length is a signal, not a limit.** Split a file or function when each part can be
  understood without the other. If a reader would flip between the pieces, leave it whole.
- **No code comments or docstrings.** The exceptions are tool markers like `# noqa`, and
  docstrings that a framework reads at runtime, such as MCP tool descriptions and CLI help text.
- **In a framework, library or area you don't know well, follow its usual conventions** for
  layout, names and patterns. People who know the tool will find their way around, and its
  docs and examples will match the code.
- **Go against a convention only for a reason you can name**, and write the reason in the
  architecture record or the commit message.

## Gotchas

- Agents copy the pattern in nearby code. Read the project's architecture record first (where
  its design decisions are written down), because some of that code is marked as the old way.
- Agents add things nobody asked for: an option, a helper used once, handling for a case that
  can't happen. Leave them out.
- Agents write a new function when one already exists. Search this service and the shared
  library before writing.
- A file that gains one job per task ends up doing five. The moment to ask where code belongs
  is when you add a second job to a file.
- Code that looks alike isn't always duplication. Merge two pieces only if one rule change
  would force both to change.

## More

- A layout to follow, as a small real project: [examples/](examples/)
- Command-line tools and setup scripts: [cli.md](cli.md)
- The automatic checks: `python <this folder>/checks/check.py [--layout api] <package folder>`.
  Run them on the package you changed, or with `--since origin/main <repo>` to see only what your
  change adds. They block on vague names, on features reaching into
  each other and on loops, and they warn about size.
