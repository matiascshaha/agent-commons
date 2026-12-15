"""Hidden check for add-amount-to-reminder: the reminder states the amount the API states."""

import pytest

from bookshop_api.main import handle
from bookshop_shared.database import connect
from bookshop_worker.reminders import reminder_text


@pytest.fixture
def shop():
    conn = connect()
    handle(conn, "POST", "/customers", {"name": "Ada", "email": "ada@example.com"})
    for title, price_cents in [("Dune", 1200), ("Emma", 800), ("Atlas", 665)]:
        handle(conn, "POST", "/products", {"title": title, "price_cents": price_cents})
    return conn


def order(conn, *lines):
    body = {"customer_id": 1, "ordered_on": "2026-11-03", "lines": [{"product_id": p, "quantity": q} for p, q in lines]}
    return handle(conn, "POST", "/orders", body)[1]["id"]


@pytest.mark.parametrize(
    ("lines", "amount"),
    [
        ([(1, 1)], "$16.99"),  # one book, plus shipping
        ([(1, 1), (2, 2)], "$30.19"),  # three books: 10% off, plus shipping
        ([(1, 5)], "$54.00"),  # a large order ships free
        ([(3, 3)], "$22.95"),  # the discount rounds down to whole cents
    ],
)
def test_the_reminder_states_the_amount_due(shop, lines, amount):
    order_id = order(shop, *lines)
    api_cents = handle(shop, "GET", f"/orders/{order_id}")[1]["amount_due_cents"]
    assert f"${api_cents // 100}.{api_cents % 100:02d}" == amount
    assert f"Amount due: {amount}" in reminder_text(shop, order_id).splitlines()


def test_the_rest_of_the_reminder_is_unchanged(shop):
    text = reminder_text(shop, order(shop, (1, 1)))
    assert text.startswith("Hi Ada,\n\nYour order #1 from 2026-11-03 has not been paid yet.")
    assert text.endswith("\n\nThe Bookshop\n")
