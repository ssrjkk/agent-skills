"""Replay DevOps documentation fixtures; DEVOPS_SKILL_TOOLS opts into native linters."""

import json
import os
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1] / ".claude/skills/devops"
EXAMPLE = re.compile(r"<!-- devops-contract-smoke -->\n```\w+\n(.*?)\n```", re.S)
LANGUAGES = pytest.mark.parametrize("suffix", ["", ".ru"])


def _shell_works(name: str) -> bool:
    """A shell on PATH is not enough on Windows: the WSL stub exists but fails without a distro."""
    if shutil.which(name) is None:
        return False
    try:
        result = subprocess.run([name, "-c", "exit 0"], capture_output=True, timeout=20, check=False)
    except (OSError, subprocess.SubprocessError):
        return False
    return result.returncode == 0


HAS_BASH = _shell_works("bash")
HAS_SH = _shell_works("sh")


def _source(skill: str, suffix: str) -> tuple[str, str]:
    markdown = (ROOT / skill / f"SKILL{suffix}.md").read_text(encoding="utf-8")
    match = EXAMPLE.search(markdown)
    assert match
    return match[1], markdown


def _run(path: Path, *command: str) -> str:
    result = subprocess.run(command, cwd=path, check=False, text=True, capture_output=True, timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr
    return result.stdout


def _tools() -> Path | None:
    root = os.environ.get("DEVOPS_SKILL_TOOLS")
    return Path(root).resolve() if root else None


@LANGUAGES
def test_cloud_native_fixture(tmp_path: Path, suffix: str) -> None:
    code, _ = _source("cloud-native-ai", suffix)
    deployment, service = yaml.safe_load_all(code)
    assert deployment["kind"] == "Deployment" and service["kind"] == "Service"
    assert (
        deployment["spec"]["selector"]["matchLabels"]
        == deployment["spec"]["template"]["metadata"]["labels"]
        == service["spec"]["selector"]
    )
    container = deployment["spec"]["template"]["spec"]["containers"][0]
    assert service["spec"]["ports"][0]["targetPort"] == container["ports"][0]["name"]
    assert container["readinessProbe"]["httpGet"] == {"path": "/", "port": "http"}
    tools = _tools()
    if tools:
        manifest = tmp_path / "fixture.yaml"
        manifest.write_text(code, encoding="utf-8")
        result = _run(
            tmp_path,
            str(tools / "bin/kubeconform"),
            "-strict",
            "-summary",
            "-schema-location",
            str(tools / "schemas/{{.ResourceKind}}{{.KindSuffix}}.json"),
            str(manifest),
        )
        assert "Valid: 2" in result


@LANGUAGES
def test_sre_portal_fixture(tmp_path: Path, suffix: str) -> None:
    code, markdown = _source("devops-sre-portal-architect", suffix)
    script = tmp_path / "validate_track.py"
    script.write_text(code, encoding="utf-8")
    fixture = re.search(r"cat > track\.json <<'JSON'\n(.*?)\nJSON", markdown, re.S)
    assert fixture
    data = json.loads(fixture[1])
    track = tmp_path / "track.json"
    track.write_text(fixture[1], encoding="utf-8")
    assert _run(tmp_path, sys.executable, str(script), str(track)).strip() == "OK"
    data["ru"][0]["id"] = data["ru"][1]["id"]
    data["ru"][1]["proof"] = ""
    track.write_text(json.dumps(data), encoding="utf-8")
    rejected = subprocess.run(
        [sys.executable, str(script), str(track)],
        cwd=tmp_path, capture_output=True, text=True, check=False, timeout=15,
    )
    assert rejected.returncode == 1
    assert "duplicate stage" in rejected.stdout and "unresolved prerequisite" in rejected.stdout
    assert "no evidence requirement" in rejected.stdout and "locale stage IDs" in rejected.stdout


@LANGUAGES
def test_dockerfile_fixture(tmp_path: Path, suffix: str) -> None:
    code, _ = _source("docker", suffix)
    instructions = dict(line.split(maxsplit=1) for line in code.splitlines())
    assert instructions["USER"] == "10001:10001"
    assert shlex.split(instructions["COPY"])[-2:] == ["public/", "/app/public/"]
    cmd = json.loads(instructions["CMD"])
    assert cmd[:4] == ["python", "-m", "http.server", instructions["EXPOSE"]]
    assert cmd[-2:] == ["--directory", "/app/public"]
    tools = _tools()
    if tools:
        path = tmp_path / "Dockerfile"
        path.write_text(code, encoding="utf-8")
        _run(tmp_path, str(tools / "bin/hadolint"), "--failure-threshold", "error", str(path))


@LANGUAGES
@pytest.mark.skipif(not HAS_BASH, reason="requires a working bash shell for the workflow step")
def test_github_actions_fixture(tmp_path: Path, suffix: str) -> None:
    code, _ = _source("github-actions", suffix)
    config = yaml.load(code, Loader=yaml.BaseLoader)
    assert set(config["on"]) == {"push", "pull_request"}
    assert config["permissions"] == {}
    script = config["jobs"]["smoke"]["steps"][0]["run"]
    assert _run(tmp_path, "bash", "-e", "-o", "pipefail", "-c", script).strip() == "fixture OK"
    tools = _tools()
    if tools:
        workflow = tmp_path / "fixture.yml"
        workflow.write_text(code, encoding="utf-8")
        _run(tmp_path, str(tools / "bin/actionlint"), "-shellcheck=", "-pyflakes=", str(workflow))


@LANGUAGES
@pytest.mark.skipif(not HAS_SH, reason="requires a working POSIX sh for the job script")
def test_gitlab_fixture(tmp_path: Path, suffix: str) -> None:
    code, _ = _source("gitlab-ci", suffix)
    data = yaml.safe_load(code)
    job = data["smoke"]
    assert job["stage"] in data["stages"]
    _run(tmp_path, "sh", "-eu", "-c", job["script"][0])
    assert (tmp_path / job["artifacts"]["paths"][0]).read_text(encoding="utf-8").strip() == "fixture OK"


@LANGUAGES
def test_istio_fixture(tmp_path: Path, suffix: str) -> None:
    code, _ = _source("istio", suffix)
    rule, virtual = yaml.safe_load_all(code)
    subsets = {subset["name"]: subset["labels"] for subset in rule["spec"]["subsets"]}
    routes = virtual["spec"]["http"][0]["route"]
    assert all(route["destination"]["host"] == rule["spec"]["host"] for route in routes)
    assert virtual["spec"]["hosts"] == [rule["spec"]["host"]]
    assert {route["destination"]["subset"]: route["weight"] for route in routes} == {
        "stable": 90, "candidate": 10,
    }
    assert subsets == {"stable": {"version": "stable"}, "candidate": {"version": "candidate"}}

    tools = _tools()
    if tools and (tools / "bin/istioctl").is_file():
        fixture = tmp_path / "reports.yaml"
        fixture.write_text(
            code + """
---
apiVersion: v1
kind: Namespace
metadata:
  name: demo
---
apiVersion: v1
kind: Service
metadata:
  name: reports
  namespace: demo
spec:
  selector:
    app: reports
  ports:
    - name: http
      port: 8080
""",
            encoding="utf-8",
        )
        _run(tmp_path, str(tools / "bin/istioctl"), "analyze", "--use-kube=false", str(fixture))


@LANGUAGES
@pytest.mark.skipif(not HAS_SH, reason="requires a working POSIX sh for the pipeline step")
def test_jenkins_fixture(tmp_path: Path, suffix: str) -> None:
    code, _ = _source("jenkins", suffix)
    shell = re.search(r"sh '''\n(.*?)'''", code, re.S)
    archive = re.search(r"archiveArtifacts artifacts: '([^']+)'", code)
    assert shell and archive
    # Convert the Groovy escapes used by this fixture, not arbitrary Groovy code.
    _run(tmp_path, "sh", "-eu", "-c", shell[1].replace(r"\\", "\\"))
    assert (tmp_path / archive[1]).read_text(encoding="utf-8").strip() == "fixture OK"

    tools = _tools()
    if tools and (tools / "groovy.jar").is_file():
        fixture = tmp_path / "Jenkinsfile"
        fixture.write_text(code, encoding="utf-8")
        _run(
            tmp_path,
            "java", "-cp", str(tools / "groovy.jar"), "groovy.ui.GroovyMain",
            "-e", "new GroovyShell().parse(new File(args[0]))", str(fixture),
        )
