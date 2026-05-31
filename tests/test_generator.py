from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

from meta.meta_tooling.generator import generate_tools_from_openapi


SPEC = Path("examples/support/openapi.yaml")


def test_generate_tools_from_openapi(tmp_path: Path) -> None:
    generated = generate_tools_from_openapi(SPEC, tmp_path)

    assert [item.name for item in generated] == [
        "list_orders",
        "get_order",
        "create_discount_voucher",
    ]
    source = (tmp_path / "list_orders.py").read_text(encoding="utf-8")
    assert "def list_orders(" in source
    assert 'method="GET"' in source
    assert 'path_template="/orders"' in source


def test_generated_tool_is_importable(tmp_path: Path) -> None:
    generate_tools_from_openapi(SPEC, tmp_path)
    module_path = tmp_path / "get_order.py"
    import_spec = spec_from_file_location("get_order", module_path)

    assert import_spec is not None
    assert import_spec.loader is not None

    module = module_from_spec(import_spec)
    import_spec.loader.exec_module(module)

    assert module.get_order.tool_name == "get_order"

