# Reviewing a change against the code standard

Failure here means the next person can't guess where something lives, or can't understand it
quickly once there. Report only that. Formatting is the linter's job, and the checks already
cover vague names, size, and features reaching into each other.

Ask these of the change:

1. Findable. Would someone guess where the new code lives from the folder and file names alone?
2. Named. Does each new name say what the thing provides, and still match its contents after
   this change?
3. Placed. Is the code next to what uses it? Is anything now needed by two services but living
   in one?
4. Scoped. Does each function do only what its name says? Does each file still have one job?
5. Reused. Does the change write something that already exists in this service or the shared
   library?
6. Minimal. Is there anything the task didn't ask for?
7. Simple. Is there a plainer way, with fewer files, layers or names?
8. Record. Does it copy a pattern the architecture record marks as old, or make a new
   architecture decision? A new decision goes to the architect.

For each finding give the file and line, the question it fails, and the fix. Mark each one:

- Blocks: this change introduced it.
- Minor: worth fixing, doesn't block. Three at most.
- Already there: not this change's fault. It goes to the cleanup job.

Start with a count. If nothing fails, say "0 findings" and stop. After three rounds on one
change, ask the author to rethink the approach.
