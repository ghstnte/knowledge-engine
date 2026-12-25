"""The Dockerfile and fly.toml run the app the way Fly.io expects."""

import tomllib
from pathlib import Path

REPO_ROOT = Path(__file__).parent.parent


def test_dockerfile_runs_uvicorn_on_the_fly_port():
    dockerfile = (REPO_ROOT / "Dockerfile").read_text()
    assert "FROM python:3.12-slim" in dockerfile
    # Shell form (no square brackets), so the shell fills in ${PORT:-8080}.
    # exec makes uvicorn replace the shell, so uvicorn gets Fly's stop signal.
    expected = (
        "CMD exec uvicorn knowledge_engine.app:app --host 0.0.0.0 --port ${PORT:-8080}"
    )
    assert expected in dockerfile


def test_fly_toml_uses_one_machine_that_stops_when_idle():
    with open(REPO_ROOT / "fly.toml", "rb") as file:
        config = tomllib.load(file)
    service = config["http_service"]
    assert service["internal_port"] == 8080
    assert service["force_https"] is True
    assert service["auto_stop_machines"] == "stop"
    assert service["auto_start_machines"] is True
    assert service["min_machines_running"] == 0
