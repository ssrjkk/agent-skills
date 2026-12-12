"""Run the Academy checkout contract and optionally export its observed results."""
from __future__ import annotations

import argparse
import json
import sys
import unittest
from pathlib import Path
from wsgiref.util import setup_testing_defaults

from delivery import application


def request(query: str, *, method: str = "GET", path: str = "/quote") -> tuple[int, dict[str, object], dict[str, str]]:
    """Exercise the actual HTTP application in process, without a port or a network."""
    environ: dict = {}
    setup_testing_defaults(environ)
    environ.update(REQUEST_METHOD=method, PATH_INFO=path, QUERY_STRING=query)
    statuses: list[str] = []
    headers: dict[str, str] = {}

    def start_response(status: str, response_headers: list[tuple[str, str]]) -> None:
        statuses.append(status)
        headers.update(response_headers)

    body = b"".join(application(environ, start_response))
    assert headers["Content-Type"] == "application/json"
    assert int(headers["Content-Length"]) == len(body)
    return int(statuses[0].split(" ", 1)[0]), json.loads(body), headers


class DeliveryContract(unittest.TestCase):
    def assert_shipping(self, subtotal: int, expected: int) -> None:
        status, body, _ = request(f"subtotal_rub={subtotal}")
        self.assertEqual((status, body), (200, {"subtotal_rub": subtotal, "shipping_rub": expected}))

    def test_below_threshold(self) -> None:
        self.assert_shipping(2999, 299)

    def test_at_threshold(self) -> None:
        self.assert_shipping(3000, 0)

    def test_above_threshold(self) -> None:
        self.assert_shipping(3001, 0)

    def test_bad_input(self) -> None:
        for query in ("", "subtotal_rub=-1", "subtotal_rub=1.2", "subtotal_rub=1&subtotal_rub=2"):
            with self.subTest(query=query):
                self.assertEqual(request(query)[0], 400)

    def test_wrong_method(self) -> None:
        status, _, headers = request("subtotal_rub=3000", method="POST")
        self.assertEqual(status, 405)
        self.assertEqual(headers.get("Allow"), "GET")

    def test_unknown_route(self) -> None:
        self.assertEqual(request("", path="/missing")[0], 404)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, help="write JSON evidence to a new file")
    args = parser.parse_args()
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(DeliveryContract)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if args.report:
        report = {
            "lab": "qa-delivery-contract-v1",
            "environment": "in-process Academy simulation",
            "tests_run": result.testsRun,
            "passed": result.wasSuccessful(),
            "failed_tests": sorted(test.id().rsplit(".", 1)[-1] for test, _ in result.failures),
            "errors": sorted(test.id().rsplit(".", 1)[-1] for test, _ in result.errors),
        }
        try:
            with args.report.open("x", encoding="utf-8") as out:
                json.dump(report, out, indent=2)
                out.write("\n")
        except OSError as error:
            print(f"Could not save report: {error}", file=sys.stderr)
            return 2
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
