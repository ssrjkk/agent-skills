"""Extract the exact exercise contract from a verified upstream OpenAPI export."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

COMMIT = "4b095ef1109e707256c86a305596e746330f2725"
SHA256 = "1ee266e1a33100a3ddc9753551e5e6c3f3ed0a919d32c7f77883a5ea4818a925"
ROUTE = "/api/v1/users"


def extract(raw: bytes) -> dict:
    if hashlib.sha256(raw).hexdigest() != SHA256:
        raise ValueError("OpenAPI export does not match the pinned byte digest")
    spec = json.loads(raw)
    return {
        "source_commit": COMMIT,
        "source_sha256": SHA256,
        "api_version": spec["info"]["version"],
        "operation": f"GET {ROUTE}",
        "status": 200,
        "schema": spec["paths"][ROUTE]["get"]["responses"]["200"]["content"]["application/json"]["schema"],
        "components": {
            "schemas": {key: spec["components"]["schemas"][key] for key in ("UserListResponse", "UserResponse")}
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("export", type=Path)
    args = parser.parse_args()
    print(json.dumps(extract(args.export.read_bytes()), indent=2, ensure_ascii=False))
