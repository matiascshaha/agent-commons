# Written rules

Report where what the repo says about itself is no longer true. This job changes no files, because
either side could be the wrong one, and that is the owner's decision.

**Find it.** Read the repo's instructions, its design or architecture docs, and its README. Take each
statement that the code can confirm or contradict: where things live, what may call what, names,
commands, settings, what is built and what is not. Skip opinions and plans.

**Prove it.** Check each one against the code, and run the commands that are safe to run. Keep only
clear contradictions, with the line of the doc and the line of the code.

**Report** in the record, replacing the last report. For each contradiction: what the doc says, what
the code does, since which commit if git shows it, and which side you think should change and why.
Put the ones that would mislead someone working in the repo first.
