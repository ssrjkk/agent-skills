"""Guard the shipped teaching stack against accidental host exposure."""

from pathlib import Path

import yaml


def test_pet_project_compose_is_local_and_requires_private_credentials() -> None:
    lab = Path(__file__).resolve().parents[1] / "labs" / "pet_project_app"
    compose = yaml.safe_load((lab / "docker-compose.yml").read_text())
    services = compose["services"]
    assert set(services) == {"backend-api", "postgres", "redis", "prometheus", "loki", "grafana"}
    for name, port in {"backend-api": 8080, "prometheus": 9090, "loki": 3100, "grafana": 3000}.items():
        assert services[name]["ports"] == [f"127.0.0.1:{port}:{port}"]
    for name in ("postgres", "redis"):
        assert "ports" not in services[name]
    assert services["postgres"]["environment"]["POSTGRES_PASSWORD"].startswith("${LAB_POSTGRES_PASSWORD:?")
    grafana = services["grafana"]["environment"]
    assert grafana["GF_SECURITY_ADMIN_PASSWORD"].startswith("${LAB_GRAFANA_PASSWORD:?")
    assert grafana["GF_AUTH_ANONYMOUS_ENABLED"] == grafana["GF_USERS_ALLOW_SIGN_UP"] == "false"
    assert (lab / "Dockerfile").is_file()
    assert (lab / ".dockerignore").read_text().splitlines() == ["*", "!Dockerfile", "!main.go"]
