from bookshop_api.main import handle


def test_add_and_list_a_wishlist(shop):
    assert handle(shop, "POST", "/customers/1/wishlist", {"product_id": 2}) == (201, {"customer_id": 1, "product_id": 2})
    assert handle(shop, "POST", "/customers/1/wishlist", {"product_id": 1})[0] == 201
    assert handle(shop, "GET", "/customers/1/wishlist") == (
        200,
        {"items": [{"product_id": 2, "title": "Emma", "price_cents": 800}, {"product_id": 1, "title": "Dune", "price_cents": 1200}]},
    )


def test_a_product_is_on_a_wishlist_once(shop):
    handle(shop, "POST", "/customers/1/wishlist", {"product_id": 2})
    assert handle(shop, "POST", "/customers/1/wishlist", {"product_id": 2}) == (409, {"error": "already on wishlist"})


def test_unknown_customer_or_product(shop):
    assert handle(shop, "POST", "/customers/9/wishlist", {"product_id": 2}) == (404, {"error": "not found"})
    assert handle(shop, "POST", "/customers/1/wishlist", {"product_id": 9}) == (404, {"error": "not found"})
    assert handle(shop, "GET", "/customers/9/wishlist") == (404, {"error": "not found"})
