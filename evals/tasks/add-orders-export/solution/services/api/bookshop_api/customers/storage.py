"""SQL for customers. The older handlers in routes.py still run their own."""


def names_by_id(conn):
    return {row["id"]: row["name"] for row in conn.execute("SELECT id, name FROM customers")}
