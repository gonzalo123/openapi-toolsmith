from meta.runtime.http_client import _build_path


def test_build_path_escapes_path_parameters() -> None:
    assert _build_path("/orders/{order_id}", {"order_id": "ORD 1001"}) == "/orders/ORD%201001"

