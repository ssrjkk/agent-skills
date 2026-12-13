"""Opt-in replays of the exact learner-facing Airflow and dbt examples."""
from __future__ import annotations

import json
import os
import re
import subprocess
from pathlib import Path

import pytest

SOURCE = Path(__file__).resolve().parents[1] / ".claude/skills/data"


def _blocks(skill: str, lang: str, runner: str) -> list[str]:
    filename = "SKILL.md" if lang == "en" else "SKILL.ru.md"
    source = (SOURCE / skill / filename).read_text(encoding="utf-8")
    return re.findall(rf"(?ms)^```{runner}\n(.*?)^```$", source)


def _env(executable: str) -> dict[str, str]:
    location = os.environ.get(executable)
    if not location:
        pytest.skip(f"Set {executable} to the corresponding isolated virtual environment's bin folder.")
    return {**os.environ, "PATH": location + os.pathsep + os.environ["PATH"]}


def _run(args: list[str], cwd: Path, env: dict[str, str], *, expected: bool = True) -> str:
    p = subprocess.run(args, cwd=cwd, env=env, capture_output=True, text=True, timeout=90)
    log = p.stdout + "\n" + p.stderr
    if expected:
        assert p.returncode == 0, log
    else:
        assert p.returncode != 0, log
    return log


@pytest.mark.parametrize("lang", ["en", "ru"])
def test_dbt_documented_build_and_rerun(tmp_path: Path, lang: str) -> None:
    env = _env("DBT_SKILL_BIN")
    env.update(DBT_SEND_ANONYMOUS_USAGE_STATS="false", RAYON_NUM_THREADS="1")
    _, _, setup, replay = _blocks("dbt", lang, "bash")
    _run(["bash", "-e", "-c", setup], tmp_path, env)
    project = tmp_path / "orders-lab"
    seed = project / "seeds/orders.csv"
    assert "(2, 275)" in _run(["bash", "-e", "-c", replay], project, env)
    seed.write_text("order_id,amount_cents\nA,200\nB,125\n", encoding="utf-8")
    assert "(2, 325)" in _run(["bash", "-e", "-c", replay], project, env)
    seed.write_text("order_id,amount_cents\nA,200\nA,120\nB,125\n", encoding="utf-8")
    log = _run(["dbt", "build", "--profiles-dir", "."], project, env, expected=False)
    assert "unique_orders_order_id" in log and "FAIL" in log


@pytest.mark.parametrize("lang", ["en", "ru"])
def test_airflow_documented_dag_replays_one_partition(tmp_path: Path, lang: str) -> None:
    env = _env("AIRFLOW_SKILL_BIN")
    home, dags, output = (tmp_path / name for name in ("airflow-home", "dags", "output"))
    env.update(
        AIRFLOW_HOME=str(home), AIRFLOW__CORE__DAGS_FOLDER=str(dags), AIRFLOW__CORE__LOAD_EXAMPLES="False",
        AIRFLOW_LAB_OUTPUT=str(output), AIRFLOW__CORE__ENABLE_XCOM_PICKLING="False",
    )
    dags.mkdir()
    dag, = _blocks("airflow", lang, "python")
    (dags / "daily_orders.py").write_text(dag, encoding="utf-8")
    _run(["airflow", "db", "migrate"], tmp_path, env)
    command = ["airflow", "dags", "test", "daily_orders", "2026-02-01T00:00:00+00:00"]
    _run(command, tmp_path, env)
    path, = output.glob("*.json")
    first = path.read_bytes()
    _run(command, tmp_path, env)
    assert list(output.glob("*.json")) == [path]
    assert path.read_bytes() == first
    payload = json.loads(first)
    assert payload == {"interval": path.stem, "count": 2, "total_cents": 275}
