# Duplicates

Merge code that states the same rule in more than one place.

**Find it.** Agents often write a function that already exists, under another name. So compare what
functions do, not only their text: list the repo's functions by purpose, and look hardest across
folders and services, and at code added recently.

**Prove it.** Merge two pieces only if one rule change would force both to change. Code that only
looks alike stays apart. Then compare them case by case: inputs, defaults, errors, edge cases.

- **They behave the same:** keep the one in the better place under the repo's rules, move every
  caller to it, and delete the other. Before merging, make sure tests cover both callers; add the
  missing test first, and see it pass on the old code.
- **They differ:** one of them may be a bug. Don't choose. Report the difference with an input that
  shows it, and put it in Waiting for the owner.

Don't add options or flags to make one function serve both. If it needs them, they weren't the same.
