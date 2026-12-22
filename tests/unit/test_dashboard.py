from datetime import UTC, datetime

import pytest

from f1.dashboard import (
    DEFAULT_BAR_COLOUR,
    TABLE_COLUMNS,
    available_years,
    build_service,
    entries_to_chart,
    entries_to_table,
    meeting_label,
    team_colour_hex,
)
from f1.domain.models import FastestLapEntry
from f1.domain.services import F1DashboardService


def _entry(position: int, **overrides) -> FastestLapEntry:
    data = {
        "position": position,
        "driver_number": 4,
        "driver_name": "Lando NORRIS",
        "name_acronym": "NOR",
        "team_name": "McLaren",
        "team_colour": "ff8000",
        "lap_duration": 89.95,
        "lap_number": 2,
        "session_name": "Qualifying",
        "circuit": "Singapore",
    }
    return FastestLapEntry(**{**data, **overrides})


def test_build_service_monta_servico_sem_rede(settings_fake, mocker):
    get = mocker.patch("f1.ingestion.http_client.requests.Session.get")

    service = build_service(settings_fake)

    assert isinstance(service, F1DashboardService)
    get.assert_not_called()


def test_available_years_vai_do_atual_ate_2023():
    years = available_years(2024, today=datetime(2026, 5, 1, tzinfo=UTC))

    assert years == [2026, 2025, 2024, 2023]


def test_available_years_inclui_ano_padrao_futuro():
    years = available_years(2027, today=datetime(2026, 5, 1, tzinfo=UTC))

    assert years[0] == 2027


def test_available_years_sem_data_usa_hoje():
    assert available_years(2023)[-1] == 2023


def test_meeting_label(sample_meetings):
    singapore = next(m for m in sample_meetings if m.meeting_key == 1000)

    assert meeting_label(singapore) == "Singapore Grand Prix — Singapore"


@pytest.mark.parametrize(
    ("colour", "expected"),
    [
        ("3671c6", "#3671C6"),
        ("#FF8000", "#FF8000"),
        (None, DEFAULT_BAR_COLOUR),
        ("", DEFAULT_BAR_COLOUR),
        ("FFF", DEFAULT_BAR_COLOUR),
        ("ZZZZZZ", DEFAULT_BAR_COLOUR),
    ],
)
def test_team_colour_hex(colour, expected):
    assert team_colour_hex(colour) == expected


def test_entries_to_table_formata_colunas():
    table = entries_to_table([_entry(1), _entry(2, team_name=None)])

    assert list(table.columns) == list(TABLE_COLUMNS)
    assert table.iloc[0].to_dict() == {
        "Posição": 1,
        "Piloto": "Lando NORRIS",
        "Equipe": "McLaren",
        "Tempo": "1:29.950",
        "Volta": 2,
        "Sessão": "Qualifying",
    }
    assert table.iloc[1]["Equipe"] == "—"


def test_entries_to_table_vazio_mantem_colunas():
    assert list(entries_to_table([]).columns) == list(TABLE_COLUMNS)


def test_entries_to_chart_rotulo_unico_e_cor():
    chart = entries_to_chart([_entry(1), _entry(2, team_colour=None)])

    assert list(chart["Volta"]) == ["1. NOR (Qualifying)", "2. NOR (Qualifying)"]
    assert list(chart["Cor"]) == ["#FF8000", DEFAULT_BAR_COLOUR]
    assert list(chart["Tempo (s)"]) == [89.95, 89.95]
