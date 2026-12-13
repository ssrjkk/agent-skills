"""Replay documented Spark code and exercise the Elasticsearch client contract."""
from __future__ import annotations

import base64
import json
import os
import re
import ssl
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

SOURCE = Path(__file__).resolve().parents[1] / ".claude/skills/data"


def _example(skill: str, lang: str) -> str:
    filename = "SKILL.md" if lang == "en" else "SKILL.ru.md"
    doc = (SOURCE / skill / filename).read_text(encoding="utf-8")
    code, = (m.group(1) for m in re.finditer(r"(?ms)^```python\n(.*?)^```$", doc))
    return code


@pytest.mark.parametrize("lang", ["en", "ru"])
def test_spark_local_job_does_not_multiply_totals(lang: str, tmp_path: Path) -> None:
    launcher = os.environ.get("SPARK_SKILL_PYTHON")
    if not launcher:
        pytest.skip("Set SPARK_SKILL_PYTHON to an environment with PySpark and a compatible JDK.")
    run = subprocess.run(
        [launcher, "-c", _example("apache-spark", lang)], cwd=tmp_path, capture_output=True, text=True,
        timeout=95, env={**os.environ, "SPARK_LOCAL_IP": "127.0.0.1"}, check=True,
    )
    assert "[('A', 150, 2), ('B', 0, 0)]" in run.stdout
    assert "Physical Plan" in run.stdout


@pytest.mark.parametrize("lang", ["en", "ru"])
def test_elasticsearch_client_matches_scoped_https_fixture(lang: str, tmp_path: Path) -> None:
    if os.environ.get("ELASTIC_SKILL_FIXTURE") != "1":
        pytest.skip("Set ELASTIC_SKILL_FIXTURE=1 to run the local HTTPS client fixture.")
    cert, key = tmp_path / "cert.pem", tmp_path / "key.pem"
    subprocess.run([
        "openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "2",
        "-subj", "/CN=127.0.0.1", "-addext", "subjectAltName=IP:127.0.0.1",
        "-keyout", str(key), "-out", str(cert),
    ], check=True, capture_output=True, timeout=12)
    seen: list[tuple[str, str, dict[str, object]]] = []
    expected_auth = "Basic " + base64.b64encode(b"skill_lab_user:synthetic-pass").decode()

    class Fixture(BaseHTTPRequestHandler):
        def do_PUT(self) -> None:
            self.reply()

        def do_POST(self) -> None:
            self.reply()

        def reply(self) -> None:
            assert self.headers.get("Authorization") == expected_auth
            assert self.path.startswith("/skill-lab-")
            payload = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            seen.append((self.command, self.path, payload))
            answer: dict[str, object]
            if self.command == "POST":
                clause = payload["query"]
                ids = [{"_id": "mint"}, {"_id": "cup"}] if "match" in clause else [{"_id": "mint"}]
                answer = {"hits": {"hits": ids}}
            else:
                answer = {"acknowledged": True}
            body = json.dumps(answer).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    with ThreadingHTTPServer(("127.0.0.1", 19200), Fixture) as server:
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain(certfile=cert, keyfile=key)
        server.socket = context.wrap_socket(server.socket, server_side=True)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            run = subprocess.run(
                [sys.executable, "-c", _example("elasticsearch", lang)], cwd=tmp_path,
                env={**os.environ, "ELASTIC_LAB_CA": str(cert), "ELASTIC_LAB_PASSWORD": "synthetic-pass"},
                capture_output=True, text=True, check=True, timeout=20,
            )
        finally:
            server.shutdown()
            thread.join(timeout=3)
    assert run.stdout.strip() == "['mint']"
    assert len(seen) == 5
    prefix = seen[0][1]
    assert seen[0][2]["mappings"] == {
        "dynamic": "strict", "properties": {"description": {"type": "text"}, "category": {"type": "keyword"}}
    }
    assert seen[1][1] == prefix + "/_doc/mint?refresh=wait_for"
    assert seen[2][1] == prefix + "/_doc/cup?refresh=wait_for"
    assert seen[3] == ("POST", prefix + "/_search", {"query": {"match": {"description": "tea"}}})
    assert seen[4] == ("POST", prefix + "/_search", {
        "query": {"bool": {"must": [{"match": {"description": "tea"}}],
                           "filter": [{"term": {"category": "drink"}}]}}
    })
