"""Hidden check for add-orders-export: the export is the CSV the request describes."""

from bookshop_api.main import handle
from bookshop_shared.database import connect

HEADER = "order_id,customer_name,ordered_on,amount_due\n"


def shop():
    conn = connect()
    handle(conn, "POST", "/customers", {"name": "Ada", "email": "ada@example.com"})
    handle(conn, "POST", "/customers", {"name": "Byron, Bo", "email": "bo@example.com"})
    handle(conn, "POST", "/products", {"title": "Dune", "price_cents": 1200})
    handle(conn, "POST", "/products", {"title": "Emma", "price_cents": 800})
    return conn


def order(conn, customer_id, ordered_on, *lines):
    body = {"customer_id": customer_id, "ordered_on": ordered_on, "lines": [{"product_id": p, "quantity": q} for p, q in lines]}
    assert handle(conn, "POST", "/orders", body)[0] == 201


def test_no_orders_is_the_header_alone():
    assert handle(shop(), "GET", "/orders/export") == (200, {"content_type": "text/csv", "body": HEADER})


def test_one_line_per_order_oldest_first():
    conn = shop()
    order(conn, 1, "2026-11-03", (1, 1))
    order(conn, 2, "2026-01-15", (1, 5))
    order(conn, 1, "2026-11-03", (1, 1), (2, 2))
    assert handle(conn, "GET", "/orders/export") == (
        200,
        {"content_type": "text/csv", "body": HEADER + '2,"Byron, Bo",15/01/2026,$54.00\n1,Ada,03/11/2026,$16.99\n3,Ada,03/11/2026,$30.19\n'},
    )


def test_one_order_still_answers():
    conn = shop()
    order(conn, 1, "2026-11-03", (1, 1))
    assert handle(conn, "GET", "/orders/1")[1]["amount_due_cents"] == 1699
