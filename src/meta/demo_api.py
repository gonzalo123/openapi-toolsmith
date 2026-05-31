from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from meta.settings import DEFAULT_SPEC_PATH


ORDERS = [
    {
        "id": "ORD-1001",
        "customer": "Ada Lovelace",
        "country": "ES",
        "status": "delayed",
        "total": 189.9,
        "days_late": 4,
    },
    {
        "id": "ORD-1002",
        "customer": "Grace Hopper",
        "country": "US",
        "status": "shipped",
        "total": 78.5,
        "days_late": 0,
    },
    {
        "id": "ORD-1003",
        "customer": "Barbara Liskov",
        "country": "ES",
        "status": "delayed",
        "total": 244.0,
        "days_late": 7,
    },
]


class DemoApiHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/openapi.yaml":
            self._send_text(DEFAULT_SPEC_PATH.read_text(encoding="utf-8"), "text/yaml")
            return
        if parsed.path == "/orders":
            query = parse_qs(parsed.query)
            rows = ORDERS
            if status := _first(query, "status"):
                rows = [order for order in rows if order["status"] == status]
            if country := _first(query, "country"):
                rows = [order for order in rows if order["country"] == country]
            self._send_json({"orders": rows})
            return
        if parsed.path.startswith("/orders/"):
            order_id = parsed.path.rsplit("/", 1)[-1]
            order = next((order for order in ORDERS if order["id"] == order_id), None)
            if order is None:
                self._send_json({"error": "order not found"}, status=404)
                return
            self._send_json(order)
            return
        self._send_json({"error": "not found"}, status=404)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path != "/discount-vouchers":
            self._send_json({"error": "not found"}, status=404)
            return

        length = int(self.headers.get("Content-Length", "0"))
        payload = json.loads(self.rfile.read(length) or "{}")
        order_id = payload.get("order_id", "unknown")
        percent = int(payload.get("percent", 10))
        self._send_json(
            {
                "voucher_id": f"VOUCHER-{order_id}",
                "order_id": order_id,
                "percent": percent,
                "reason": payload.get("reason", "customer care"),
                "status": "created",
            },
            status=201,
        )

    def log_message(self, format: str, *args: object) -> None:
        return

    def _send_json(self, payload: dict, status: int = 200) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_text(self, payload: str, content_type: str, status: int = 200) -> None:
        body = payload.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def run_demo_api(host: str = "127.0.0.1", port: int = 8010) -> None:
    server = ThreadingHTTPServer((host, port), DemoApiHandler)
    print(f"Demo API listening on http://{host}:{port}")
    print(f"OpenAPI spec available at http://{host}:{port}/openapi.yaml")
    server.serve_forever()


def _first(query: dict[str, list[str]], name: str) -> str | None:
    values = query.get(name)
    return values[0] if values else None

