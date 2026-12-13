"""Replay small DevOps examples; opt in to the Kafka client and nginx tests."""

import json
import os
import re
import socket
import subprocess
import sys
import time
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen

import pytest

ROOT = Path(__file__).resolve().parents[1] / ".claude" / "skills" / "devops"


def _snippet(skill: str, file: str, language: str) -> str:
    page = (ROOT / skill / file).read_text(encoding="utf-8")
    match = re.search(rf"```{language}\n(.*?)\n```", page, re.S)
    assert match is not None, skill
    return match[1] + "\n"


@pytest.mark.parametrize("file", ["SKILL.md", "SKILL.ru.md"])
@pytest.mark.parametrize(
    ("skill", "expected"),
    [
        ("k8s-baremetal-multicluster", "CIDR allocation plan OK"),
        ("kafka", "Kafka producer configuration accepted"),
        ("linux-ebpf-troubleshooting", "Linux PSI fixture interpreted"),
        ("loki", "Loki stream label plan OK"),
    ],
)
def test_offline_devops_fixture(file: str, skill: str, expected: str) -> None:
    python = sys.executable
    if skill == "kafka":
        configured = os.getenv("OPS_SKILL_KAFKA_PYTHON")
        if not configured:
            pytest.skip("set OPS_SKILL_KAFKA_PYTHON with confluent-kafka 2.14.2 installed")
        python = configured
    run = subprocess.run(
        [python, "-c", _snippet(skill, file, "python")],
        timeout=15,
        capture_output=True,
        text=True,
        check=False,
    )
    assert run.returncode == 0, run.stdout + run.stderr
    assert run.stdout.strip() == expected


@pytest.mark.parametrize("file", ["SKILL.md", "SKILL.ru.md"])
def test_documented_kubernetes_manifest_contract(file: str) -> None:
    document = json.loads(_snippet("kubernetes", file, "json"))
    spec = document["spec"]
    template = spec["template"]
    assert document["kind"] == "Deployment"
    assert spec["selector"]["matchLabels"] == template["metadata"]["labels"]
    assert template["spec"]["automountServiceAccountToken"] is False
    container = template["spec"]["containers"][0]
    port = container["ports"][0]
    assert port["containerPort"] == 80
    for probe in ("startupProbe", "readinessProbe"):
        assert container[probe]["httpGet"] == {"path": "/", "port": port["name"]}
    assert "livenessProbe" not in container


def _loopback_ports() -> tuple[int, int]:
    with socket.socket() as first, socket.socket() as second:
        first.bind(("127.0.0.1", 0))
        second.bind(("127.0.0.1", 0))
        return int(first.getsockname()[1]), int(second.getsockname()[1])


@pytest.mark.parametrize("file", ["SKILL.md", "SKILL.ru.md"])
def test_documented_nginx_loopback_proxy(file: str, tmp_path: Path) -> None:
    nginx = os.getenv("OPS_SKILL_NGINX")
    if not nginx:
        pytest.skip("set OPS_SKILL_NGINX to a local nginx executable")
    listen, upstream = _loopback_ports()
    config = _snippet("nginx", file, "nginx")
    config = config.replace(":18080", f":{listen}").replace(":18081", f":{upstream}")
    (tmp_path / "nginx.conf").write_text(config, encoding="utf-8")
    (tmp_path / "healthz").write_bytes(b"ready\n")
    command = [nginx, "-p", f"{tmp_path}/", "-c", "nginx.conf"]
    preflight = subprocess.run(command + ["-t"], capture_output=True, text=True, timeout=10,
                               check=False)
    assert preflight.returncode == 0, preflight.stderr
    daemon = subprocess.Popen(command + ["-g", "daemon off;"], stdout=subprocess.DEVNULL,
                              stderr=subprocess.PIPE)
    try:
        for _ in range(30):
            if daemon.poll() is not None:
                raise AssertionError(daemon.communicate(timeout=5)[1].decode())
            try:
                with urlopen(f"http://127.0.0.1:{listen}/healthz", timeout=2) as response:
                    assert response.status == 200
                    assert response.read() == b"ready\n"
                    break
            except URLError:
                time.sleep(0.03)
        else:
            pytest.fail("nginx did not proxy loopback /healthz")
    finally:
        if daemon.poll() is None:
            daemon.terminate()
        daemon.communicate(timeout=10)
