from bookshop_api.main import handle


def order(shop, *lines):
    body = {"customer_id": 1, "ordered_on": "2026-11-03", "lines": [{"product_id": p, "quantity": q} for p, q in lines]}
    return handle(shop, "POST", "/orders", body)


def test_one_book_pays_shipping(shop):
    status, payload = order(shop, (1, 1))
    assert status == 201
    assert payload["amount_due_cents"] == 1200 + 499


def test_three_books_get_ten_percent_off(shop):
    assert order(shop, (1, 1), (2, 2))[1]["amount_due_cents"] == 2800 - 280 + 499


def test_a_large_order_ships_free(shop):
    assert order(shop, (1, 5))[1]["amount_due_cents"] == 6000 - 600


def test_paying_an_order(shop):
    order(shop, (1, 1))
    assert handle(shop, "POST", "/orders/1/pay")[1]["paid"] is True
    assert handle(shop, "POST", "/orders/9/pay")[0] == 404


def test_an_order_needs_a_date_and_lines(shop):
    assert handle(shop, "POST", "/orders", {"customer_id": 1, "ordered_on": "3 Nov", "lines": [{"product_id": 1, "quantity": 1}]})[0] == 400
    assert handle(shop, "POST", "/orders", {"customer_id": 1, "ordered_on": "2026-11-03", "lines": []})[0] == 400
