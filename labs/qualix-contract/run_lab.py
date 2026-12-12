"""Check synthetic Qualix response bodies against the pinned schema subset."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
TYPES = {"object": dict, "array": list, "integer": int, "string": str, "boolean": bool}
REF_PREFIX = "#/components/schemas/"


def check(value: object, schema: dict, models: dict, path: str = "$") -> list[str]:
    if "$ref" in schema:
        ref = schema["$ref"]
        if not ref.startswith(REF_PREFIX) or ref[len(REF_PREFIX):] not in models:
            raise ValueError(f"Unsupported schema reference: {ref}")
        return check(value, models[ref[len(REF_PREFIX):]], models, path)
    kind = schema["type"]
    if kind not in TYPES:
        raise ValueError(f"Unsupported schema type: {kind}")
    if type(value) is not TYPES[kind]:
        return [f"{path}: expected {kind}"]
    errors: list[str] = []
    if isinstance(value, dict):
        for name in schema.get("required", []):
            if name not in value:
                errors.append(f"{path}.{name}: required")
        for name, definition in schema.get("properties", {}).items():
            if name in value:
                errors.extend(check(value[name], definition, models, f"{path}.{name}"))
    if isinstance(value, list):
        for i, item in enumerate(value):
            errors.extend(check(item, schema["items"], models, f"{path}[{i}]"))
    return errors


def read(path: Path) -> object:
    def invalid_constant(value: str) -> None:
        raise ValueError(f"Not JSON: {value}")

    return json.loads(path.read_text(encoding="utf-8"), parse_constant=invalid_constant)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--response", type=Path, required=True, help="Synthetic JSON response file")
    parser.add_argument("--evidence", type=Path, help="New JSON report file (never overwrites)")
    args = parser.parse_args()
    try:
        contract = read(HERE / "contract.json")
        value = read(args.response)
        errors = check(value, contract["schema"], contract["components"]["schemas"])
        report = {
            "source_commit": contract["source_commit"], "operation": contract["operation"],
            "scope": "offline synthetic response, required fields and strict types only",
            "valid": not errors, "errors": errors,
        }
        output = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
        if args.evidence:
            with args.evidence.open("x", encoding="utf-8") as evidence:
                evidence.write(output)
        print(output, end="")
        return int(bool(errors))
    except (OSError, ValueError, RecursionError) as error:
        parser.exit(2, f"{error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
