import pytest

from bookshop_shared.database import connect
from bookshop_worker import reminders
from bookshop_worker.main import run_once


@pytest.fixture
def conn():
    conn = connect()
    conn.execute("INSERT INTO customers (name, email) VALUES ('Ada', 'ada@example.com')")
    conn.execute("INSERT INTO products (title, price_cents) VALUES ('Dune', 1200)")
    conn.execute("INSERT INTO orders (customer_id, ordered_on, paid) VALUES (1, '2026-11-03', 0), (1, '2026-11-01', 1)")
    conn.execute("INSERT INTO order_lines (order_id, product_id, quantity) VALUES (1, 1, 1), (2, 1, 1)")
    return conn


def test_only_unpaid_orders_are_reminded(conn):
    assert reminders.unpaid_orders(conn) == [1]


def test_the_reminder_names_the_customer_and_the_order(conn):
    text = reminders.reminder_text(conn, 1)
    assert text.startswith("Hi Ada,")
    assert "order #1 from 2026-11-03" in text


def test_the_reminder_states_the_amount_due(conn):
    assert "Amount due: $16.99" in reminders.reminder_text(conn, 1).splitlines()


def test_one_run_sends_each_reminder(conn):
    sent = []
    assert run_once(conn, lambda address, text: sent.append(address)) == 1
    assert sent == ["ada@example.com"]
