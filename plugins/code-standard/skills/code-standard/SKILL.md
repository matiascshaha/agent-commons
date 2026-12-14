---
name: code-standard
description: The one definition of good code for every project, covering names, folders, file size, ownership and reuse. Use whenever you write, move, rename or review code, and before you create a new file or folder.
---

# Code standard

The goal is that anyone can guess where something is before they look, in any project and
whoever wrote it. That only works if every session follows the same rules, so follow these
over your own preference and over older code in the repo that does it differently.

1. **Name files and folders after what the product does.** Use words the owner would say out
   loud, like `chat` or `matching`. A name that needs opening to understand is the wrong name.
2. **Never name anything `utils`, `helpers`, `common` or `misc`.** Those names fit any code, so
   they collect all of it and nobody can find it again.
3. **One job per file.** If describing a file needs "and", or the file needs divider comments,
   split it. A class or function has one job too.
4. **Search before you write.** Look for code that already does it, and reuse or extend that.
   A second copy starts to differ from the first on the next change.
5. **Each model and piece of logic has one owner.** Others import it from the owner, however
   many there are. Being used twice is not a reason to move it. Only what belongs to no
   feature (money, a page of results) goes in `shared/`. What another service or repo also
   needs goes in the project's shared library.
6. **Use the framework's standard layout where it has one.** People and agents already know it.

Stay flat until it hurts: split a folder at around ten files, and do not add a folder for one
or two.

## Layouts

Read the one for the type of project you are in:

- A Python API: [layouts/api.md](layouts/api.md)

For any other type, follow the rules above and the framework's own layout.

## Checks

`checks/check.py` finds what a machine can decide. Run it on the package you changed, before
you say you are done:

    python <this skill's folder>/checks/check.py [--layout api] <package folder>

Fix the code, not the check. Splitting a file in two just to get under the limit is not a fix
either: split it where the jobs divide. If a rule looks wrong for this case, leave the code as
the rule asks and tell whoever gave you the task.

## When the standard leaves something open

Follow the project's recorded decisions. If there is none, ask whoever owns the architecture
rather than choosing silently, because the next session would choose differently.
