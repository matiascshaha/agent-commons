from bookshop_api.main import handle


def test_products_are_listed_by_title(shop):
    status, payload = handle(shop, "GET", "/products")
    assert status == 200
    assert [item["title"] for item in payload["items"]] == ["Dune", "Emma"]
    assert payload["items"][0]["slug"] == "dune"
    assert payload["page"] == 1


def test_a_product_needs_a_price(conn):
    assert handle(conn, "POST", "/products", {"title": "Free"})[0] == 400
