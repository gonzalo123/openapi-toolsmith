from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class Parameter:
    name: str
    location: str
    required: bool
    python_name: str
    schema_type: str = "string"
    description: str = ""


@dataclass(frozen=True)
class Operation:
    method: str
    path: str
    operation_id: str
    python_name: str
    summary: str
    description: str
    parameters: list[Parameter] = field(default_factory=list)
    has_json_body: bool = False


@dataclass(frozen=True)
class OpenApiSpec:
    title: str
    version: str
    servers: list[str]
    operations: list[Operation]
    source_path: Path


@dataclass(frozen=True)
class GeneratedTool:
    name: str
    path: Path
    operation: Operation


JsonObject = dict[str, Any]

