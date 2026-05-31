from pathlib import Path

from meta.meta_tooling.openapi import load_openapi, to_identifier


SPEC = Path("examples/support/openapi.yaml")


def test_load_openapi_operations() -> None:
    spec = load_openapi(SPEC)

    assert spec.title == "Support Commerce API"
    assert [operation.python_name for operation in spec.operations] == [
        "list_orders",
        "get_order",
        "create_discount_voucher",
    ]
    assert spec.operations[1].parameters[0].name == "order_id"


def test_to_identifier_keeps_python_safe_names() -> None:
    assert to_identifier("GET /orders/{order-id}") == "get_orders_order_id"
    assert to_identifier("class") == "class_"
    assert to_identifier("123 import") == "tool_123_import"

