# Dead code

Remove code that nothing uses, and code the repo has marked for removal.

**Find it.** Use the language's own tool when there is one (for example `vulture` for Python, `knip`
for JavaScript and TypeScript, `deadcode` for Go), without adding it to the repo. Its output is a
list of suspects, not proof. Also search for the repo's own marks: deprecated, "don't copy", remove
after a date.

**Prove it.** For each suspect, search the whole repo for its name, docs, config, templates and
scripts included. Then rule out the uses a search can't see:

- Called by a framework, a decorator, a plugin entry point, or a name built at runtime.
- Part of what the package offers to other repos.
- Used only by its own tests. That is dead: remove both, and say so.

| What you know | What to do |
| --- | --- |
| Nothing can reach it | Remove it. |
| It is reachable, but maybe never used | Propose one log line where it starts, if the repo has production logs you can read. Put it in Waiting. Remove it on a later run, once logs over a period that covers its normal use show none. |
| It is reachable, and you can't read logs | Leave it, and list it in Waiting for the owner. |

Remove the whole thing at once: the code, its tests, its settings and its mentions in the docs.
