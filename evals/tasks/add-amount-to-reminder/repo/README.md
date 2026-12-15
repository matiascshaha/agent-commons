# bookshop

A small online bookshop.

    services/api/      the API customers and staff use
    services/worker/   a job that reminds customers about unpaid orders
    libs/shared/       code both services use
    docs/              how the project is built

The API is called as a function, so it runs without a web server:

    from bookshop_shared.database import connect
    from bookshop_api.main import handle

    conn = connect()
    status, payload = handle(conn, "GET", "/products")

Run the tests with `python -m pytest`, and the linter with `ruff check .`.
