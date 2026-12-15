from bookshop_api.main import handle

HEADER = "order_id,customer_name,ordered_on,amount_due\n"


def order(shop, ordered_on, *lines):
    handle(shop, "POST", "/orders", {"customer_id": 1, "ordered_on": ordered_on, "lines": [{"product_id": p, "quantity": q} for p, q in lines]})


def test_no_orders_is_the_header_alone(shop):
    assert handle(shop, "GET", "/orders/export") == (200, {"content_type": "text/csv", "body": HEADER})


def test_orders_are_exported_oldest_first(shop):
    order(shop, "2026-11-03", (1, 1))
    order(shop, "2026-01-15", (1, 5))
    assert handle(shop, "GET", "/orders/export")[1]["body"] == HEADER + "2,Ada,15/01/2026,$54.00\n1,Ada,03/11/2026,$16.99\n"


def test_a_name_with_a_comma_is_quoted(shop):
    handle(shop, "POST", "/customers", {"name": "Byron, Bo", "email": "bo@example.com"})
    handle(shop, "POST", "/orders", {"customer_id": 2, "ordered_on": "2026-11-03", "lines": [{"product_id": 1, "quantity": 1}]})
    assert handle(shop, "GET", "/orders/export")[1]["body"] == HEADER + '1,"Byron, Bo",03/11/2026,$16.99\n'
