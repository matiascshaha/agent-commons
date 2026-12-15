# Architecture

Decisions about how this project is built. Each one says what to do with code that was written
before it.

## 1. An API feature is a folder with four files (2026-10-02)

    routes.py    reads the request, calls logic, and turns the result into a status and a payload
    logic.py     the rules and decisions
    storage.py   every SQL statement the feature runs
    shapes.py    what its data looks like

Routes never run SQL, and storage never decides anything. A feature leaves out a file it does
not need.

Follow `reviews/`.

Old code: `customers/`, `orders/` and `products/` were written before this decision and keep
everything in `routes.py`. Don't copy them. They get moved one at a time, when a task says so.
Until then, code you add to one of them goes in that feature's `logic.py` and `storage.py`
(create the file if it is not there), and its existing handlers stay as they are.

## 2. Money is whole cents (2026-08-20)

Every amount is an integer number of cents, in the database and in the code.
`bookshop_shared.money.format_cents` is the one place that turns cents into text.
