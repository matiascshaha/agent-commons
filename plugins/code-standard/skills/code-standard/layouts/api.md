# Layout: a Python API

One folder per feature, named after what the product does, with the same file names in each.
If you know one feature, you know them all. The API, website and mobile app of one product use
the same feature names.

```
api/
  main.py          starts the app and connects the features' routes
  config.py        settings
  chat/
    routes.py      the addresses it answers: read the request, call logic, return the result
    logic.py       the decisions it makes
    storage.py     reading and saving its data
    shapes.py      what its data looks like
  characters/
    routes.py  logic.py  storage.py  shapes.py
  database/        the connection and migrations
  shared/          only what belongs to no feature; often not needed
```

A feature leaves out a file it does not need. When `logic.py` has more than one job, move one
into its own file in the same feature, named after that job (`chat/moderation.py`).

## Who may use what

- `routes` calls `logic`, and `logic` calls `storage`. Only `storage` uses `database/`, so a
  change to the data touches one file.
- Other features use a feature's `logic` and `shapes`, and nothing else in it. `Character`
  belongs to `characters/`, and chat gets one by asking `characters/logic.py`.
- A feature that needs only part of another's data can have its own small shape, such as a
  `ChatPartner` with a name and a photo.
- Two features never depend on each other in a loop. A loop means the split is wrong, so ask
  whoever owns the architecture.

Adding a top-level folder is an architecture decision, not a detail of the change.

`check.py --layout api` checks who uses what, finds loops, and finds files that sit outside a
feature. It cannot tell whether a new folder is a good one.
