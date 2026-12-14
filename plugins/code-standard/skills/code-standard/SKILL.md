---
name: code-standard
description: How this owner wants code organized, covering where files go, what they are named, and when to add a file, folder, helper or layer. Use when writing, moving, renaming or reviewing code, and before creating a file or folder.
---

# Code standard

The owner wants to guess where something lives before looking, and to understand it quickly
once there. When two options both seem fine, take the simpler one: fewer files, fewer layers,
fewer names to learn.

## Where things go and what they're called

The owner cares about this most, so it is firmer than the rest.

Name files and folders in full words after what they provide, specific enough to guess the
contents: `invoice_totals`, not `helpers`. If no specific name fits, the grouping is wrong, so
regroup instead of settling for a vague name.

Put code next to the one thing that uses it, and move it up only when a second thing needs
it. Code that more than one service needs lives once, in the project's shared library, and
each service uses it from there. Copies in separate services drift apart, and nobody notices
until they disagree.

Add to an existing file when a maintainer would look for the code there. A new file is for a
distinct idea that earns its own name. A new top-level folder changes the project's shape, so
ask whoever owns the architecture.

## Size

Length is a signal, not a limit. Split a file or function when each part can be understood
without the other. If a reader would flip between the pieces, leave it whole.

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
- Reviewing someone else's change: [review.md](review.md)
- The automatic checks: `python <this folder>/checks/check.py [--layout api] <package folder>`.
  Run them on the package you changed. They block on vague names, on features reaching into
  each other and on loops, and they warn about size.
