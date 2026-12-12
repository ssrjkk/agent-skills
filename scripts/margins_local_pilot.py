"""Real, loopback-only llama.cpp smoke benchmark; not the four-arm provider benchmark."""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import statistics
import time
import urllib.request
from collections.abc import Callable
from contextlib import suppress
from pathlib import Path
from urllib.parse import urlsplit

from claude_skills.margins.core import Block, Capabilities, Mode, plan

ARMS = ("baseline", "concise", "margins-calibration")
BOILERPLATE = "METRICS HEARTBEAT collector ready"
SYSTEM = (
    "Read all instructions. Return only one JSON object with the fields case, failed, and reason. "
    "Use no markdown. Do not alter case-sensitive identifiers. Only lines starting FAILURE are failures. "
    "Reason is the word after reason=. Do not mistake heartbeat telemetry for a test result."
)
CASES = (
    ("B-7", "unitTotal", "timeout"),
    ("R-2", "XMLInput", "mismatch"),
    ("K-9", "cacheResume", "missing"),
)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *_args, **_kwargs):
        return None


def local_endpoint(raw: str) -> str:
    parsed = urlsplit(raw)
    if (parsed.scheme != "http" or parsed.hostname not in ("127.0.0.1", "::1")
            or parsed.username is not None or parsed.password is not None
            or parsed.path not in ("", "/") or parsed.query or parsed.fragment
            or parsed.port is None or not 1 <= parsed.port <= 65535):
        raise ValueError("Use an explicit HTTP loopback origin, for example http://127.0.0.1:8080")
    return raw.rstrip("/") + "/completion"


def request_payload(arm: str, model: str, seed: int, case: tuple[str, str, str]) -> dict:
    code, failed, reason = case
    body = f"case={code}\n" + (BOILERPLATE + "\n") * 40 + f"FAILURE {failed} reason={reason}\n"
    communication = ""
    if arm == "margins-calibration":
        result = plan(
            [Block(SYSTEM), Block(body, kind="log", foldable=True, exit_code=0)],
            Capabilities(model, "llama.cpp /completion"),
            workload="local-log-extraction", mode=Mode.ADAPTIVE, complexity="simple",
            pinned_prefix=1, safe_duplicate_lines=frozenset({BOILERPLATE}), calibrate=True,
        )
        if result.blocks[0].text != SYSTEM or "FAILURE " not in result.blocks[1].text or not result.gate.enabled:
            raise RuntimeError("Calibration did not preserve the protected task content")
        body = result.blocks[1].text
        communication = result.communication or ""
    elif arm == "concise":
        communication = "Be concise."
    elif arm != "baseline":
        raise ValueError("Unsupported local pilot arm")
    return {
        "prompt": f"<|im_start|>system\n{SYSTEM}<|im_end|>\n<|im_start|>user\n{body}\n{communication}"
                  "<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n",
        "n_predict": 96, "temperature": 0, "seed": seed, "cache_prompt": False, "stream": False,
        "stop": ["<|im_end|>", "<|endoftext|>"],
    }


def send(endpoint: str, payload: dict, timeout: float) -> dict:
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
    req = urllib.request.Request(
        endpoint, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json"},
    )
    with opener.open(req, timeout=timeout) as response:
        raw = response.read(1_048_577)
    if len(raw) > 1_048_576:
        raise ValueError("Local runtime response exceeds the pilot limit")
    data = json.loads(raw)
    if not isinstance(data, dict):
        raise ValueError("Expected a llama.cpp completion object")
    return data


def evaluate(response: dict, case: tuple[str, str, str]) -> dict:
    source = response.get("content")
    if not isinstance(source, str):
        raise ValueError("Missing completion text")
    output = None
    with suppress(ValueError):
        output = json.loads(source)
    correct_shape = isinstance(output, dict) and set(output) == {"case", "failed", "reason"}
    values = dict(zip(("case", "failed", "reason"), case, strict=True))
    matches = int(correct_shape) + sum(
        isinstance(output, dict) and output.get(k) == v for k, v in values.items()
    )
    response_keys = {"input_tokens": "tokens_evaluated", "output_tokens": "tokens_predicted"}
    counts = {name: response.get(key) for name, key in response_keys.items()}
    if any(type(value) is not int or value < 0 for value in counts.values()):
        raise ValueError("Local runtime did not report measured token counts")
    return {**counts, "cached_input_tokens": None, "tool_calls": 0, "tests_passed": matches,
            "tests_total": 4, "quality": matches / 4, "cost_usd": None,
            "output_sha256": hashlib.sha256(source.encode()).hexdigest()}


def run_pilot(
    model: str, client: str, repeats: int, seed: int, transport: Callable[[dict], dict],
) -> dict:
    if not model.strip() or not client.strip() or not 1 <= repeats <= 10:
        raise ValueError("Model, runtime version and 1–10 repeats are required")
    samples = []
    schedule = random.Random(seed)
    for trial in range(repeats):
        for case in CASES:
            arms = list(ARMS)
            schedule.shuffle(arms)
            for arm in arms:
                start = time.perf_counter_ns()
                payload = request_payload(arm, model, seed + trial, case)
                optimizer_ms = (time.perf_counter_ns() - start) / 1e6 if arm == "margins-calibration" else 0
                result = transport(payload)
                elapsed_ms = (time.perf_counter_ns() - start) / 1e6
                samples.append({
                    "arm": arm, "case": case[0], "trial": trial + 1, **evaluate(result, case),
                    "elapsed_ms": elapsed_ms, "optimizer_ms": optimizer_ms,
                })
    summary = {}
    for arm in ARMS:
        rows = [r for r in samples if r["arm"] == arm]
        summary[arm] = {
            "samples": len(rows), "tests_passed": sum(r["tests_passed"] for r in rows),
            "tests_total": sum(r["tests_total"] for r in rows),
            **{f"median_{key}": statistics.median(r[key] for r in rows)
               for key in ("input_tokens", "output_tokens", "elapsed_ms", "optimizer_ms")},
        }
    return {
        "schema": 1, "kind": "local-llama-completion-pilot", "model": model, "client": client,
        "repeats": repeats, "seed": seed, "cache_requested": False, "cache_verified": False,
        "limitations": ["Single completion, no executable tools", "Only three arms; no Caveman proxy",
                        "Calibration permits explicitly selected transforms; not auto-on",
                        "No billed cost or warm-cache result"],
        "samples": samples, "summary": summary,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--endpoint", required=True, help="HTTP loopback llama.cpp server")
    parser.add_argument("--model", required=True, help="Exact Qwen3 model ID, revision and quantization")
    parser.add_argument("--client", required=True, help="Exact llama.cpp runtime version")
    parser.add_argument("--repeats", type=int, default=2)
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--timeout", type=float, default=30)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        endpoint = local_endpoint(args.endpoint)
        if not 0 < args.timeout <= 120:
            raise ValueError("Timeout must be between 0 and 120 seconds")
        if args.output.exists():
            raise ValueError("Choose a new output file")
        report = run_pilot(args.model, args.client, args.repeats, args.seed,
                           lambda item: send(endpoint, item, args.timeout))
        with args.output.open("x", encoding="utf-8") as out:
            json.dump(report, out, indent=2)
            out.write("\n")
    except (OSError, ValueError) as error:
        parser.exit(2, f"{error}\n")


if __name__ == "__main__":
    main()
