"""Fixtures compartilhadas: respostas JSON da OpenF1 e modelos de exemplo."""

import json
from pathlib import Path
from typing import Any

import pytest

from f1.domain.models import Driver, Lap, Meeting, Session
from f1.utils.config import Settings

FIXTURES_DIR = Path(__file__).parent / "fixtures"


def _load(name: str) -> list[dict[str, Any]]:
    return json.loads((FIXTURES_DIR / f"{name}.json").read_text(encoding="utf-8"))


@pytest.fixture
def meetings_payload() -> list[dict[str, Any]]:
    """Resposta bruta do endpoint `meetings`."""
    return _load("meetings")


@pytest.fixture
def sessions_payload() -> list[dict[str, Any]]:
    """Resposta bruta do endpoint `sessions`."""
    return _load("sessions")


@pytest.fixture
def laps_payload() -> list[dict[str, Any]]:
    """Resposta bruta do endpoint `laps` (sessões 9001 e 9002)."""
    return _load("laps")


@pytest.fixture
def drivers_payload() -> list[dict[str, Any]]:
    """Resposta bruta do endpoint `drivers` (sessões 9001 e 9002)."""
    return _load("drivers")


@pytest.fixture
def sample_meetings(meetings_payload: list[dict[str, Any]]) -> list[Meeting]:
    """Meetings de 2024, fora de ordem cronológica."""
    return [Meeting.model_validate(item) for item in meetings_payload]


@pytest.fixture
def sample_sessions(sessions_payload: list[dict[str, Any]]) -> list[Session]:
    """Sessões do meeting 1000: corrida, classificação e um treino cancelado."""
    return [Session.model_validate(item) for item in sessions_payload]


@pytest.fixture
def sample_laps(laps_payload: list[dict[str, Any]]) -> list[Lap]:
    """Voltas válidas e inválidas (pit out, `null` e zero)."""
    return [Lap.model_validate(item) for item in laps_payload]


@pytest.fixture
def sample_drivers(drivers_payload: list[dict[str, Any]]) -> list[Driver]:
    """Pilotos das sessões 9001 e 9002 (o #44 não está cadastrado)."""
    return [Driver.model_validate(item) for item in drivers_payload]


@pytest.fixture
def settings_fake() -> Settings:
    """Configurações fixas, sem depender do ambiente."""
    return Settings(
        base_url="https://openf1.test/v1",
        request_timeout=5.0,
        default_year=2024,
        top_n_laps=5,
        log_level="INFO",
    )
