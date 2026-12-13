"""Run the exact bilingual DevOps fixtures without external services."""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

SKILLS = Path(__file__).resolve().parents[1] / ".claude/skills/devops"


@pytest.mark.parametrize(
    ("slug", "output"),
    [
        ("ai-gpu-infra-llmops", "GPU scheduling precheck: PASS"),
        ("ansible", "local desired-state convergence: PASS"),
        ("argocd", "GitOps inventory preview: PASS"),
        ("aws-lambda", "standard SQS partial batch: PASS"),
        ("ci-cd-gitops-iac", "Terraform plan removal precheck: PASS"),
    ],
)
@pytest.mark.parametrize("filename", ["SKILL.md", "SKILL.ru.md"])
def test_bilingual_devops_fixture(
    slug: str, output: str, filename: str, tmp_path: Path
) -> None:
    text = (SKILLS / slug / filename).read_text(encoding="utf-8")
    blocks = re.findall(r"^```python\n(.*?)^```$", text, re.MULTILINE | re.DOTALL)
    assert len(blocks) == 1
    script = tmp_path / "demo.py"
    script.write_text(blocks[0], encoding="utf-8")
    run = subprocess.run(
        [sys.executable, "-I", "-S", str(script)],
        cwd=tmp_path, capture_output=True, check=False, text=True, timeout=10,
    )
    assert run.returncode == 0, run.stderr
    assert run.stdout.strip() == output

@pytest.mark.parametrize("filename", ["SKILL.md", "SKILL.ru.md"])
@pytest.mark.parametrize(
    ("slug", "expected"),
    [
        ("ai-gpu-infra-llmops", {"resources": {"limits": {"nvidia.com/gpu": 2}}}),
        ("ansible", [{"hosts": "localhost", "gather_facts": False, "tasks": [{
            "name": "Converge example configuration",
            "ansible.builtin.copy": {
                "dest": "{{ playbook_dir }}/demo-config.txt", "content": "mode=demo\n", "mode": "0600",
            },
        }]}]),
        ("argocd", {"spec": {"syncPolicy": {"automated": {
            "enabled": False, "prune": False, "selfHeal": False, "allowEmpty": False,
        }}}}),
        ("aws-lambda", {"FunctionResponseTypes": ["ReportBatchItemFailures"]}),
    ],
)
def test_exact_native_yaml_shape(slug: str, expected: object, filename: str) -> None:
    text = (SKILLS / slug / filename).read_text(encoding="utf-8")
    blocks = re.findall(r"^```yaml\n(.*?)^```$", text, re.MULTILINE | re.DOTALL)
    assert len(blocks) == 1
    assert yaml.safe_load(blocks[0]) == expected
