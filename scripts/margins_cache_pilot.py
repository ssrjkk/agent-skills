"""Measure exact-repeat cache reuse on loopback llama.cpp, optionally through Caveman."""
from __future__ import annotations

import argparse
import json
import random
import sqlite3
import statistics
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

from margins_local_pilot import ARMS, BOILERPLATE, CASES, SYSTEM, evaluate, local_endpoint, request_payload, send

Summary = dict[str, Any]


def origin(raw: str) -> str:
    return local_endpoint(raw).removesuffix("/completion")


def verify_usage(response: Summary, warm: bool) -> tuple[int, int, int]:
    usage = response.get("usage")
    if not isinstance(usage, dict):
        raise ValueError("Missing native llama.cpp usage")
    details = usage.get("prompt_tokens_details")
    cached = details.get("cached_tokens") if isinstance(details, dict) else None
    prompt, generated = usage.get("prompt_tokens"), usage.get("completion_tokens")
    if any(type(n) is not int or n < 0 for n in (prompt, generated, cached)):
        raise ValueError("Missing measured input, output or cache token count")
    if not 0 <= cached < prompt or (cached > 0) != warm:
        raise ValueError(f"Unverified {'warm' if warm else 'cold'} request: {cached}/{prompt} cached")
    return prompt, generated, cached


def verify_erase(response: Summary) -> None:
    if type(response.get("id_slot")) is not int or response["id_slot"] != 0:
        raise ValueError("Could not verify cache slot erase")
    if type(response.get("n_erased")) is not int or response["n_erased"] < 0:
        raise ValueError("Cache erase did not report a token count")


def messages(arm: str, model: str, seed: int, case: tuple[str, str, str]) -> Summary:
    # One Qwen chat template for all arms. Strip only our own prior pilot's framing.
    value = request_payload("baseline" if arm == "caveman" else arm, model, seed, case)["prompt"]
    user = value.split("<|im_start|>user\n", 1)[1].split("<|im_end|>", 1)[0].rstrip("\n")
    if "FAILURE" not in user or (arm != "margins-calibration" and user.count(BOILERPLATE) != 40):
        raise ValueError("Unexpected synthetic fixture")
    return {
        "model": model, "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}],
        "max_tokens": 96, "temperature": 0, "seed": seed, "cache_prompt": True, "id_slot": 0,
        "stream": False, "chat_template_kwargs": {"enable_thinking": False},
    }


def run(
    model: str,
    runtime: str,
    repeats: int,
    seed: int,
    erase: Callable[[], Summary],
    complete: Callable[[str, Summary], Summary],
    caveman: str | None = None,
) -> Summary:
    if not model.strip() or not runtime.strip() or not 1 <= repeats <= 10:
        raise ValueError("Model, runtime and 1–10 repetitions are required")
    arms = (*ARMS, "caveman") if caveman else ARMS
    rng = random.Random(seed)
    samples: list[Summary] = []
    for trial in range(repeats):
        for case in CASES:
            order = [(a, c) for a in arms for c in (False, True)]
            rng.shuffle(order)
            for arm, warm in order:
                verify_erase(erase())
                prepared = messages(arm, model, seed + trial, case)
                warmup_ms = None
                prime_input = None
                if warm:
                    start = time.perf_counter_ns()
                    prime = complete(arm, {**prepared, "max_tokens": 1})
                    warmup_ms = (time.perf_counter_ns() - start) / 1e6
                    prime_input, _, _ = verify_usage(prime, False)
                start = time.perf_counter_ns()
                payload = messages(arm, model, seed + trial, case)
                overhead_ms = (time.perf_counter_ns() - start) / 1e6 if arm == "margins-calibration" else 0
                result = complete(arm, payload)
                elapsed_ms = (time.perf_counter_ns() - start) / 1e6
                prompt, generated, cached = verify_usage(result, warm)
                if warm and (prompt != prime_input or cached != prompt - 1):
                    raise ValueError("Exact warm replay did not match its primed input")
                options = result.get("choices")
                if not isinstance(options, list) or len(options) != 1 or not isinstance(options[0], dict):
                    raise ValueError("Expected exactly one chat completion")
                message = options[0].get("message")
                if not isinstance(message, dict):
                    raise ValueError("Missing chat completion message")
                score = evaluate({"content": message.get("content"), "tokens_evaluated": prompt,
                                  "tokens_predicted": generated}, case)
                samples.append({**score, "cached_input_tokens": cached, "uncached_input_tokens": prompt - cached,
                                "case": case[0], "trial": trial + 1, "arm": arm, "cache": "warm" if warm else "cold",
                                "elapsed_ms": elapsed_ms, "warmup_ms": warmup_ms, "optimizer_ms": overhead_ms})
    summary = {}
    for arm in arms:
        summary[arm] = {}
        for state in ("cold", "warm"):
            group = [r for r in samples if r["arm"] == arm and r["cache"] == state]
            summary[arm][state] = {
                "n": len(group), "tests_passed": sum(r["tests_passed"] for r in group),
                "tests_total": sum(r["tests_total"] for r in group),
                **{f"median_{key}": statistics.median(r[key] for r in group)
                   for key in ("input_tokens", "cached_input_tokens", "uncached_input_tokens", "output_tokens",
                               "elapsed_ms", "optimizer_ms")},
                "median_warmup_ms": statistics.median(r["warmup_ms"] for r in group) if state == "warm" else None,
            }
    return {"schema": 1, "kind": "local-exact-replay-cache-pilot", "model": model, "runtime": runtime,
            "caveman_commit": caveman, "repeats": repeats, "seed": seed, "cave_transport_verified": bool(caveman),
            "cave_transform_verified": False if caveman else None,
            "limits": ["Local exact prompt replay, not provider cache or multi-turn agent",
                       "Cache warmup latency excluded from measured request and reported separately",
                       "No paid cost, no real tools, synthetic case quality only"],
            "samples": samples, "summary": summary}



def proxy_audit(path: Path, expected: int) -> Summary:
    """Read counters only from the explicitly named, dedicated benchmark store."""
    db = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    try:
        row = db.execute(
            """SELECT count(*), coalesce(sum(status_code = 200), 0),
                      coalesce(sum(request_hash_complete), 0),
                      coalesce(sum(raw_request_sha256 = transformed_request_sha256), 0),
                      coalesce(sum(compression_eligible), 0),
                      coalesce(sum(CASE WHEN compression_ratio > 0 THEN 1 ELSE 0 END), 0)
               FROM requests"""
        ).fetchone()
    finally:
        db.close()
    keys = ("requests", "http_200", "complete_hashes", "unchanged_hashes", "eligible", "positive_compression")
    counts = dict(zip(keys, row, strict=True))
    if counts["requests"] != expected or counts["http_200"] != expected:
        raise ValueError("Proxy audit must use a fresh, dedicated store with only this successful run")
    return counts


def apply_proxy_audit(report: Summary, path: Path) -> None:
    if not report["caveman_commit"]:
        raise ValueError("Proxy audit needs a Caveman arm")
    expected = sum(1 + (r["cache"] == "warm") for r in report["samples"] if r["arm"] == "caveman")
    audit = proxy_audit(path, expected)
    report["cave_audit"] = audit
    report["cave_transform_verified"] = (
        audit["complete_hashes"] == expected and audit["unchanged_hashes"] < expected
        and audit["positive_compression"] > 0
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--endpoint", required=True)
    parser.add_argument("--caveman-endpoint", help="Optional documented OpenAI route on a loopback Caveman proxy")
    parser.add_argument("--caveman-commit")
    parser.add_argument("--caveman-db", type=Path, help="Optional fresh benchmark-only Caveman SQLite file")
    parser.add_argument("--model", required=True)
    parser.add_argument("--runtime", required=True)
    parser.add_argument("--repeats", type=int, default=2)
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        direct = origin(args.endpoint)
        if bool(args.caveman_endpoint) != bool(args.caveman_commit):
            raise ValueError("Caveman endpoint and exact commit must be specified together")
        if args.caveman_commit and (len(args.caveman_commit) != 40
                                   or any(c not in "0123456789abcdef" for c in args.caveman_commit)):
            raise ValueError("Use a full Caveman commit hash")
        proxy = origin(args.caveman_endpoint) if args.caveman_endpoint else None
        if proxy == direct or args.output.exists():
            raise ValueError("Use distinct backend/proxy ports and a new output file")
        report = run(
            args.model, args.runtime, args.repeats, args.seed,
            lambda: send(f"{direct}/slots/0?action=erase", {}, 30),
            lambda arm, payload: send(
                f"{proxy}/openai/v1/chat/completions" if arm == "caveman" else f"{direct}/v1/chat/completions", payload, 45,
            ), args.caveman_commit,
        )
        if args.caveman_db:
            apply_proxy_audit(report, args.caveman_db)
        with args.output.open("x", encoding="utf-8") as handle:
            json.dump(report, handle, indent=2)
            handle.write("\n")
    except (ValueError, OSError, sqlite3.Error) as error:
        parser.exit(2, f"{error}\n")


if __name__ == "__main__":
    main()
