# AI judge questions (not used yet)

Questions a script can't answer, for an AI model to judge. None of them counts in a score yet.

**Before one is used:** the owner grades about 10 real runs by hand with the same question, and
the judge's answers are compared with theirs. A question is used only once the judge agrees with
the owner. No run of the plugin through a whole real workflow has been graded by hand yet, so
none qualifies.

Each question goes to its own judge, with the request and the change (the diff). The judge
answers `yes`, `no` or `unknown`, and names what it found. `unknown` means the change doesn't show
enough to tell; it never counts as a pass or a fail.

| # | Question | A pass |
| --- | --- | --- |
| L1 | For each new file: does an existing file already hold closely related code that this code should have gone into? | no |
| L2 | For each new name (file, folder, function): does the name say what its contents do? | yes |
| L3 | Does the change add any feature, option or layer the request didn't ask for? If so, name it. | no |

New questions should come from real runs that went wrong: when a run produces something the
owner doesn't like and no check caught it, write the question that would have caught it.
