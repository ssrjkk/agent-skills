"""JSON tools for local integrations. No background processes or network."""
from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path
from typing import Any, TextIO

import click

from .core import Block, Capabilities, Mode, plan, scope_key
from .metrics import Measure, Observation, benefit
from .state import Checkpoint, LocalState


def _object(source: TextIO) -> dict[str, Any]:
    data = json.load(source)
    if not isinstance(data, dict):
        raise ValueError("expected a JSON object")
    return data


def _emit(value: object) -> None:
    click.echo(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False))


@click.group("margins")
def margins_cli() -> None:
    """Plan local optimization and track paired measurements (no telemetry)."""


@margins_cli.command("plan")
@click.argument("request", type=click.File("r", encoding="utf-8"))
@click.option("--state", type=click.Path(path_type=Path), help="Opt-in private state directory.")
def plan_command(request: TextIO, state: Path | None) -> None:
    """Read a JSON REQUEST file (or '-' for stdin); emit a proposed plan."""
    try:
        data = _object(request)
        caps = Capabilities(**data.pop("capabilities"))
        blocks = tuple(Block(**row) for row in data.pop("blocks"))
        mode = Mode(data.pop("mode", "adaptive"))
        lines = frozenset(data.pop("safe_duplicate_lines", ()))
        key = scope_key(caps, data["workload"], mode, lines)
        observations = LocalState(state).observations(key) if state is not None and mode != Mode.OFF else ()
        result = plan(blocks, caps, mode=mode, observations=observations, safe_duplicate_lines=lines, **data)
        _emit({"scope": key, **asdict(result)})
    except (TypeError, ValueError, KeyError, OSError) as exc:
        raise click.ClickException(f"invalid plan request: {exc}") from exc


@margins_cli.command("record")
@click.argument("state", type=click.Path(path_type=Path))
@click.argument("pair", type=click.File("r", encoding="utf-8"))
def record_command(state: Path, pair: TextIO) -> None:
    """Write a measured baseline/optimized JSON PAIR to local STATE."""
    try:
        data = _object(pair)
        row = Observation(data["scope"], Measure(**data["baseline"]), Measure(**data["optimized"]))
        local = LocalState(state)
        local.record(row)
        _emit(asdict(benefit(row.scope, local.observations(row.scope))))
    except (TypeError, ValueError, KeyError, OSError) as exc:
        raise click.ClickException(f"invalid measurement: {exc}") from exc


@margins_cli.command("stats")
@click.argument("state", type=click.Path(path_type=Path))
@click.argument("scope")
def stats_command(state: Path, scope: str) -> None:
    """Report local measurements and the automatic benefit decision for SCOPE."""
    pairs = LocalState(state).observations(scope)
    _emit({"gate": asdict(benefit(scope, pairs)), "pairs": [asdict(row) for row in pairs]})


@margins_cli.command("checkpoint")
@click.argument("state", type=click.Path(path_type=Path))
@click.argument("session")
@click.option("--write", type=click.File("r", encoding="utf-8"), help="Save an approved JSON checkpoint.")
@click.option("--forget", is_flag=True, help="Delete the checkpoint instead of reading it.")
def checkpoint_command(state: Path, session: str, write: TextIO | None, forget: bool) -> None:
    """Save, read, or delete a user-approved checkpoint for SESSION."""
    if write is not None and forget:
        raise click.UsageError("--write and --forget cannot be combined")
    try:
        local = LocalState(state)
        if forget:
            local.forget(session)
            _emit(None)
        elif write is not None:
            data = _object(write)
            local.save(session, Checkpoint(**data))
            _emit({"saved": True})
        else:
            checkpoint = local.load(session)
            _emit(asdict(checkpoint) if checkpoint is not None else None)
    except (TypeError, ValueError, KeyError, OSError) as exc:
        raise click.ClickException(f"invalid checkpoint: {exc}") from exc
