from datetime import datetime, timezone
from pathlib import Path

import pytest
import yaml

from job_radar.config import parse_profile

ROOT = Path(__file__).resolve().parent.parent
FIXTURES = Path(__file__).parent / "fixtures"
NOW = datetime(2026, 12, 20, 12, 0, tzinfo=timezone.utc)


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    """Tests must never touch the internet (PRINCIPLES.md 9)."""
    import socket

    def blocked(*args, **kwargs):
        raise RuntimeError("network access in tests is not allowed")

    monkeypatch.setattr(socket.socket, "connect", blocked)
    monkeypatch.setattr(socket, "create_connection", blocked)


@pytest.fixture
def raw_profile():
    return yaml.safe_load((ROOT / "config" / "profile.example.yaml").read_text())


@pytest.fixture
def profile(raw_profile):
    for name in raw_profile["sources"]:
        raw_profile["sources"][name]["enabled"] = True
    return parse_profile(raw_profile)


def fixture_bytes(name: str) -> bytes:
    return (FIXTURES / name).read_bytes()
