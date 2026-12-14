# A Python API

One folder per feature, named after what the product does, with the same file names in each.
If you know one feature, you know them all.

    main.py          starts the app and connects the features' routes
    config.py        settings
    chat/
      routes.py      the addresses it answers: read the request, call logic, return the result
      logic.py       the decisions it makes
      storage.py     reading and saving its data
      shapes.py      what its data looks like
    characters/      the same files; it has no routes of its own yet, so no routes.py
    database/        the connection

Who may use what:

- `routes` calls `logic`, and `logic` calls `storage`. Only `storage` uses `database/`, so a
  change to the data touches one file.
- Another feature uses a feature's `logic` and `shapes`, and nothing else in it. `Character`
  belongs to `characters/`, and chat gets one by asking `characters/logic.py`.
- Two features never depend on each other in a loop. A loop means the split is wrong.

`checks/check.py --layout api` checks all three.
