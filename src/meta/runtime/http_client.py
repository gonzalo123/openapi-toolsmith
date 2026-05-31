from __future__ import annotations

import os
from typing import Any
from urllib.parse import quote

import requests


def request_api(
    *,
    method: str,
    path_template: str,
    path_params: dict[str, Any] | None = None,
    query_params: dict[str, Any] | None = None,
    json_body: dict[str, Any] | None = None,
    timeout: int = 15,
) -> dict[str, Any]:
    base_url = os.getenv("TOOLSMITH_API_BASE_URL", "http://127.0.0.1:8010")
    path = _build_path(path_template, path_params or {})
    query = {key: value for key, value in (query_params or {}).items() if value is not None}

    response = requests.request(
        method=method,
        url=f"{base_url.rstrip('/')}{path}",
        params=query,
        json=json_body,
        timeout=timeout,
    )
    try:
        body = response.json()
    except ValueError:
        body = response.text

    return {
        "status_code": response.status_code,
        "ok": response.ok,
        "body": body,
    }


def _build_path(path_template: str, path_params: dict[str, Any]) -> str:
    path = path_template
    for key, value in path_params.items():
        path = path.replace("{" + key + "}", quote(str(value), safe=""))
    return path

