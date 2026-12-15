from bookshop_api.main import handle


def test_create_and_get_a_customer(conn):
    assert handle(conn, "POST", "/customers", {"name": "Ada", "email": "ada@example.com"}) == (201, {"id": 1, "name": "Ada", "email": "ada@example.com"})
    assert handle(conn, "GET", "/customers/1") == (200, {"id": 1, "name": "Ada", "email": "ada@example.com"})


def test_an_email_is_used_once(shop):
    assert handle(shop, "POST", "/customers", {"name": "Other", "email": "ada@example.com"})[0] == 409


def test_unknown_customer(conn):
    assert handle(conn, "GET", "/customers/9") == (404, {"error": "not found"})
    assert handle(conn, "GET", "/nowhere") == (404, {"error": "not found"})
