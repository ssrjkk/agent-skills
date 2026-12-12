"""Reproducible matched four-arm In the Margins benchmark, with an offline protocol fixture.

See the source's request/response schema and --help. The adapter is a trusted,
user-supplied executable, not a command from a workload or a model.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

ARMS = ("baseline", "concise", "caveman", "margins")
CAVEMAN = "https://github.com/JuliusBrussee/caveman"
SHA = re.compile(r"[0-9a-f]{40}")
COUNT = ("input_tokens", "output_tokens", "cached_input_tokens", "cache_write_input_tokens", "tool_calls", "tests_passed", "tests_total")
MAY_BE_MISSING = ("input_tokens", "output_tokens", "cached_input_tokens", "cache_write_input_tokens", "cost_usd", "optimizer_tokens")
MEASURES = (*COUNT, "cost_usd", "quality", "optimizer_ms", "optimizer_tokens", "elapsed_ms")


def _digest(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def load_cases(path: Path) -> tuple[list[dict[str, str]], str]:
    raw = path.read_bytes()
    tasks = json.loads(raw)
    if not isinstance(tasks, list) or not tasks:
        raise ValueError("cases must be a nonempty JSON list")
    used = set()
    for task in tasks:
        if (
            not isinstance(task, dict)
            or set(task) != {"id", "prompt", "rubric", "test_suite"}
            or any(not isinstance(v, str) or not v.strip() for v in task.values())
            or task["id"] in used
        ):
            raise ValueError("case must have unique id, prompt, rubric, and pinned test_suite strings")
        used.add(task["id"])
    return tasks, _digest(raw)


def _number(name: str, value: Any, integer: bool = False) -> None:
    if type(value) not in ((int,) if integer else (int, float)) or value < 0 or value > sys.maxsize or not math.isfinite(value):
        raise ValueError(f"invalid metric: {name}")


def validate(response: Any, req: dict[str, Any], measured: bool) -> dict[str, Any]:
    src = "provider" if measured else "synthetic"
    if not isinstance(response, dict) or response.get("usage_source") != src:
        raise ValueError(f"adapter must declare usage_source={src}")
    if any(response.get(k) != req[k] for k in ("arm", "model", "client", "case_id", "cache_state", "trial", "seed")):
        raise ValueError("adapter result does not match requested arm/model/client/case/cache/trial/seed")
    if req["arm"] == "caveman" and response.get("caveman_commit") != req["caveman_commit"]:
        raise ValueError("the Caveman arm must report the exact requested upstream commit")
    if measured and response.get("cache_state_verified") is not True:
        raise ValueError("adapter must verify cold/warm setup before timing the task")
    metrics = response.get("metrics")
    if not isinstance(metrics, dict):
        raise TypeError("metrics object missing")
    fields = set(MEASURES) - {"elapsed_ms"}
    if set(metrics) != fields:
        raise ValueError(f"adapter metrics must be exactly: {', '.join(sorted(fields))}")
    for key in sorted(fields):
        if key in MAY_BE_MISSING and metrics[key] is None:
            continue
        _number(key, metrics[key], key in (*COUNT, "optimizer_tokens"))
    if (metrics["cached_input_tokens"] is not None or metrics["cache_write_input_tokens"] is not None) and metrics["input_tokens"] is None:
        raise ValueError("cache counts require total input tokens")
    if metrics["input_tokens"] is not None and (metrics["cached_input_tokens"] or 0) + (metrics["cache_write_input_tokens"] or 0) > metrics["input_tokens"]:
        raise ValueError("cache subsets exceed total input tokens")
    if metrics["tests_total"] < 1 or metrics["tests_passed"] > metrics["tests_total"] or not 0 <= metrics["quality"] <= 1:
        raise ValueError("invalid test counts or rubric quality (must be 0–1)")
    wall = response.get("elapsed_ms")
    _number("elapsed_ms", wall)
    if metrics["optimizer_ms"] > wall:
        raise ValueError("optimizer overhead exceeds reported elapsed time")
    return {**metrics, "elapsed_ms": wall}


def _fixture(req: dict[str, Any]) -> dict[str, Any]:
    n = ARMS.index(req["arm"])
    # Deliberately artificial counts; CI checks the protocol, not an AI model.
    return {
        **{k: req[k] for k in ("arm", "model", "client", "case_id", "cache_state", "caveman_commit", "trial", "seed")},
        "usage_source": "synthetic",
        "elapsed_ms": 50 + n,
        "metrics": {
            "input_tokens": 100 + n,
            "output_tokens": 20 - n,
            "cached_input_tokens": 25 if req["cache_state"] == "warm" else 0,
            "cache_write_input_tokens": None,
            "cost_usd": None,
            "tool_calls": 3,
            "tests_passed": 2,
            "tests_total": 2,
            "quality": 0.75,
            "optimizer_tokens": 0,
            "optimizer_ms": n,
        },
    }


def _external(command: list[str], req: dict[str, Any], timeout: float) -> tuple[dict[str, Any], float]:
    # The local operator supplies the runner argv explicitly; no shell or network
    # behavior of our own. Every arm starts in an empty work directory.
    executable = shutil.which(command[0])
    if executable is None:
        raise ValueError("runner executable not found")
    command = [str(Path(executable).resolve()), *command[1:]]
    start = time.perf_counter_ns()
    with tempfile.TemporaryDirectory(prefix="margins-bench-") as workdir:
        # Send prompt/rubric to the runner, but do not store them in the report.
        result = subprocess.run(
            command,
            cwd=workdir,
            input=json.dumps(req),
            text=True,
            encoding="utf-8",
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            timeout=timeout,
            check=False,
        )
    runner_ms = (time.perf_counter_ns() - start) / 1e6
    if result.returncode != 0:
        raise ValueError(f"runner exited with status {result.returncode}; no report will be written")
    response = json.loads(result.stdout)
    if not isinstance(response, dict):
        raise TypeError("runner output must be one JSON object")
    return response, runner_ms


def summarize(rows: list[dict[str, Any]], measured: bool) -> dict[str, Any]:
    output = {}
    baseline = {(r["case_id"], r["cache_state"], r["trial"]): r for r in rows if r["arm"] == "baseline"}
    for arm in ARMS:
        samples = [r for r in rows if r["arm"] == arm]
        peers = [baseline[(r["case_id"], r["cache_state"], r["trial"])] for r in samples]
        metrics = {}
        for field in MEASURES:
            data = [r["metrics"][field] for r in samples]
            # Null means unreported, never zero; incomplete coverage stays visible.
            present = [i for i in data if i is not None]
            metrics[field] = {
                "n": len(present),
                "median": statistics.median(present) if present else None,
            }
        if any(r["metrics"]["tests_total"] != b["metrics"]["tests_total"] for r, b in zip(samples, peers, strict=True)):
            raise ValueError("matched arms must run the same number of tests")
        regressions = sum(
            r["metrics"]["tests_passed"] < b["metrics"]["tests_passed"] or r["metrics"]["quality"] < b["metrics"]["quality"]
            for r, b in zip(samples, peers, strict=True)
        )
        paired = {}
        for field in ("elapsed_ms", "cost_usd", "tool_calls", "input_tokens", "output_tokens", "cached_input_tokens"):
            diffs = [
                b["metrics"][field] - r["metrics"][field]
                for r, b in zip(samples, peers, strict=True)
                if r["metrics"][field] is not None and b["metrics"][field] is not None
            ]
            paired[field] = {"n": len(diffs), "median": statistics.median(diffs) if diffs else None}
        output[arm] = {
            "samples": len(samples),
            "metrics": metrics,
            "paired_baseline_minus_arm": paired,
            "paired_quality_or_test_regressions": regressions,
            "net_benefit_observed": (
                None
                if not measured
                else not regressions
                and all(r["metrics"]["tests_passed"] == r["metrics"]["tests_total"] for r in samples)
                and any(paired[k]["n"] == len(samples) and paired[k]["median"] > 0 for k in ("cost_usd", "elapsed_ms"))
            ),
        }
    return output


def benchmark(
    cases: list[dict[str, str]],
    case_digest: str,
    *,
    model: str,
    client: str,
    caveman_commit: str,
    runner: list[str] | None,
    repeats: int = 3,
    seed: int = 2026,
    timeout: float = 300,
) -> dict[str, Any]:
    if repeats < 1 or not isinstance(seed, int) or isinstance(seed, bool) or not math.isfinite(timeout) or timeout <= 0:
        raise ValueError("repeats and timeout must be positive; seed must be an integer")
    if not SHA.fullmatch(caveman_commit):
        raise ValueError("Caveman commit is required as a 40-character lowercase git SHA")
    if not model.strip() or not client.strip() or not cases:
        raise ValueError("model, client, and cases cannot be empty")
    rows = []
    rng = random.Random(seed)
    for trial in range(repeats):
        for case in cases:
            for cache_state in ("cold", "warm"):
                arms = list(ARMS)
                rng.shuffle(arms)
                for arm in arms:
                    req = {
                        "schema": 1,
                        "arm": arm,
                        "model": model,
                        "client": client,
                        "case_id": case["id"],
                        "prompt": case["prompt"],
                        "rubric": case["rubric"],
                        "test_suite": case["test_suite"],
                        "trial": trial,
                        "seed": seed + trial,
                        "cache_state": cache_state,
                        "caveman_repository": CAVEMAN,
                        "caveman_commit": caveman_commit,
                        "concise_instruction": "Be concise without omitting necessary details." if arm == "concise" else None,
                    }
                    result, runner_ms = _external(runner, req, timeout) if runner is not None else (_fixture(req), None)
                    rows.append(
                        {
                            "case_id": case["id"],
                            "cache_state": cache_state,
                            "trial": trial,
                            "arm": arm,
                            "runner_wall_ms_including_setup": runner_ms,
                            "metrics": validate(result, req, runner is not None),
                        }
                    )
    return {
        "schema": 1,
        "data_kind": "adapter_reported_measurements" if runner is not None else "synthetic_protocol_fixture",
        "model": model,
        "client": client,
        "caveman_repository": CAVEMAN,
        "caveman_commit": caveman_commit,
        "cases_sha256": case_digest,
        "seed": seed,
        "repeats": repeats,
        "rows": rows,
        "summary": {state: summarize([r for r in rows if r["cache_state"] == state], runner is not None) for state in ("cold", "warm")},
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", type=Path, required=True, help="JSON list of {id,prompt,rubric,test_suite} objects")
    parser.add_argument("--output", type=Path, required=True, help="New file only; will not replace an existing report")
    parser.add_argument("--model", required=True, help="Exact provider model/version")
    parser.add_argument("--client", required=True, help="Exact client/agent version")
    parser.add_argument("--caveman-commit", required=True, help="Exact full upstream SHA")
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--timeout", type=float, default=300, help="Adapter timeout, seconds")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--fixture", action="store_true", help="Protocol-only CI run, no model or provider")
    source.add_argument("--runner", nargs=argparse.REMAINDER, help="Trusted executable and arguments; this option must be last")
    options = parser.parse_args(argv)
    if options.runner == []:
        parser.error("--runner needs an executable")
    if options.output.exists():
        parser.error("--output already exists")
    try:
        cases, digest = load_cases(options.cases)
        report = benchmark(
            cases,
            digest,
            model=options.model,
            client=options.client,
            caveman_commit=options.caveman_commit,
            runner=options.runner,
            repeats=options.repeats,
            seed=options.seed,
            timeout=options.timeout,
        )
        with options.output.open("x", encoding="utf-8") as handle:
            json.dump(report, handle, indent=2, allow_nan=False)
            handle.write("\n")
    except (OSError, TypeError, ValueError, subprocess.TimeoutExpired) as exc:
        parser.exit(2, f"benchmark aborted: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
