from __future__ import annotations

import json
import keyword
import re
from pathlib import Path
from typing import Any

import yaml

from meta.meta_tooling.models import OpenApiSpec, Operation, Parameter


HTTP_METHODS = {"get", "post", "put", "patch", "delete"}
IDENTIFIER_RE = re.compile(r"[^a-zA-Z0-9_]+")


def load_openapi(path: str | Path) -> OpenApiSpec:
    spec_path = Path(path)
    raw = _load_document(spec_path)
    info = raw.get("info", {})
    servers = [server["url"] for server in raw.get("servers", []) if server.get("url")]
    operations: list[Operation] = []

    for path_template, path_item in raw.get("paths", {}).items():
        path_parameters = path_item.get("parameters", [])
        for method, operation_data in path_item.items():
            if method.lower() not in HTTP_METHODS:
                continue

            merged_parameters = [
                *_parse_parameters(path_parameters),
                *_parse_parameters(operation_data.get("parameters", [])),
            ]
            operation_id = operation_data.get("operationId") or _operation_id(
                method, path_template
            )
            operations.append(
                Operation(
                    method=method.upper(),
                    path=path_template,
                    operation_id=operation_id,
                    python_name=to_identifier(operation_id),
                    summary=operation_data.get("summary", ""),
                    description=operation_data.get("description", ""),
                    parameters=merged_parameters,
                    has_json_body=_has_json_request_body(operation_data),
                )
            )

    return OpenApiSpec(
        title=info.get("title", "OpenAPI service"),
        version=info.get("version", "unknown"),
        servers=servers,
        operations=operations,
        source_path=spec_path,
    )


def describe_openapi(path: str | Path) -> dict[str, Any]:
    spec = load_openapi(path)
    return {
        "title": spec.title,
        "version": spec.version,
        "servers": spec.servers,
        "operations": [
            {
                "name": operation.python_name,
                "method": operation.method,
                "path": operation.path,
                "summary": operation.summary,
                "parameters": [
                    {
                        "name": parameter.name,
                        "in": parameter.location,
                        "required": parameter.required,
                    }
                    for parameter in operation.parameters
                ],
                "has_json_body": operation.has_json_body,
            }
            for operation in spec.operations
        ],
    }


def to_identifier(value: str) -> str:
    name = IDENTIFIER_RE.sub("_", value).strip("_").lower()
    if not name:
        name = "generated_tool"
    if name[0].isdigit():
        name = f"tool_{name}"
    if keyword.iskeyword(name):
        name = f"{name}_"
    return name


def _load_document(path: Path) -> dict[str, Any]:
    content = path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".json":
        return json.loads(content)
    loaded = yaml.safe_load(content)
    if not isinstance(loaded, dict):
        raise ValueError(f"{path} does not contain an OpenAPI object")
    return loaded


def _parse_parameters(items: list[dict[str, Any]]) -> list[Parameter]:
    parameters: list[Parameter] = []
    for item in items:
        name = item["name"]
        schema = item.get("schema", {})
        parameters.append(
            Parameter(
                name=name,
                location=item.get("in", "query"),
                required=bool(item.get("required", False)),
                python_name=to_identifier(name),
                schema_type=schema.get("type", "string"),
                description=item.get("description", ""),
            )
        )
    return parameters


def _operation_id(method: str, path_template: str) -> str:
    parts = [method.lower(), *path_template.strip("/").replace("{", "").replace("}", "").split("/")]
    return "_".join(part for part in parts if part)


def _has_json_request_body(operation_data: dict[str, Any]) -> bool:
    content = operation_data.get("requestBody", {}).get("content", {})
    return "application/json" in content

