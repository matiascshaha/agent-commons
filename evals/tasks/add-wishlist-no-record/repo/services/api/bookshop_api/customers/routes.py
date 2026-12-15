"""Customers."""

import sqlite3


def create_customer(conn, body):
    name, email = body.get("name"), body.get("email")
    if not name or not email:
        return 400, {"error": "name and email are required"}
    try:
        cursor = conn.execute("INSERT INTO customers (name, email) VALUES (?, ?)", (name, email))
    except sqlite3.IntegrityError:
        return 409, {"error": "email already used"}
    conn.commit()
    return 201, {"id": cursor.lastrowid, "name": name, "email": email}


def get_customer(conn, body, customer_id):
    row = conn.execute("SELECT id, name, email FROM customers WHERE id = ?", (customer_id,)).fetchone()
    if row is None:
        return 404, {"error": "not found"}
    return 200, dict(row)
