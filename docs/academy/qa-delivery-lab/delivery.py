"""Synthetic checkout API for the Academy. No network server is started."""
from __future__ import annotations

import json
from collections.abc import Callable
from urllib.parse import parse_qs

FREE_FROM = 3_000
STANDARD_SHIPPING = 299


def shipping_rub(subtotal: int) -> int:
    # Exercise: repair the cutoff after reading the failing HTTP test.
    return 0 if subtotal > FREE_FROM else STANDARD_SHIPPING


def application(environ: dict, start_response: Callable[[str, list[tuple[str, str]]], None]) -> list[bytes]:
    if environ["PATH_INFO"] != "/quote":
        status, payload = "404 Not Found", {"error": "unknown route"}
    elif environ["REQUEST_METHOD"] != "GET":
        status, payload = "405 Method Not Allowed", {"error": "use GET"}
    else:
        query = parse_qs(environ.get("QUERY_STRING", ""), keep_blank_values=True)
        amounts = query.get("subtotal_rub", [])
        if len(amounts) != 1 or not amounts[0].isascii() or not amounts[0].isdigit() or len(amounts[0]) > 7:
            status, payload = "400 Bad Request", {"error": "provide one subtotal_rub from 0 to 9999999"}
        else:
            subtotal = int(amounts[0])
            status, payload = "200 OK", {"subtotal_rub": subtotal, "shipping_rub": shipping_rub(subtotal)}
    body = json.dumps(payload, separators=(",", ":")).encode()
    headers = [("Content-Type", "application/json"), ("Content-Length", str(len(body)))]
    if status.startswith("405 "):
        headers.append(("Allow", "GET"))
    start_response(status, headers)
    return [body]
