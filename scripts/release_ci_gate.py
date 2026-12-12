"""Fail closed unless the latest expected main-push run passed for this commit."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

WORKFLOWS = {"validate.yml", "codeql.yml"}


def require_success(payload: object, workflow: str, sha: str) -> int:
    if workflow not in WORKFLOWS or not isinstance(payload, dict) or not isinstance(payload.get("workflow_runs"), list):
        raise ValueError("Missing expected workflow run list")
    if len(sha) != 40 or any(char not in "0123456789abcdef" for char in sha):
        raise ValueError("Expected a full commit SHA")
    matches: list[dict[str, Any]] = [
        run for run in payload["workflow_runs"] if isinstance(run, dict)
        and run.get("path") == f".github/workflows/{workflow}" and run.get("event") == "push"
        and run.get("head_branch") == "main" and run.get("head_sha") == sha
    ]
    if not matches:
        raise ValueError(f"No {workflow} main push for {sha}")
    for run in matches:
        if any(type(run.get(key)) is not int or run[key] < 1 for key in ("id", "run_number", "run_attempt")):
            raise ValueError("Missing workflow run identity")
    latest = max(matches, key=lambda run: (run["run_number"], run["run_attempt"]))
    if latest.get("status") != "completed" or latest.get("conclusion") != "success":
        raise ValueError(f"Latest {workflow} run {latest['id']} did not complete successfully")
    return latest["id"]


def main() -> None:
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("workflow", choices=sorted(WORKFLOWS))
    cli.add_argument("sha")
    cli.add_argument("api_response", type=Path)
    args = cli.parse_args()
    try:
        run_id = require_success(json.loads(args.api_response.read_text("utf-8")), args.workflow, args.sha)
    except (OSError, ValueError) as error:
        cli.exit(1, f"{error}\n")
    print(f"Checked {args.workflow} run {run_id} for {args.sha}")


if __name__ == "__main__":
    main()
