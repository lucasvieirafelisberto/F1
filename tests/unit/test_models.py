from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from f1.domain.models import Driver, FastestLapEntry, Lap, Meeting, Session


def test_meeting_fixture_converte_campos(sample_meetings):
    singapore = next(m for m in sample_meetings if m.meeting_key == 1000)

    assert singapore.meeting_name == "Singapore Grand Prix"
    assert singapore.date_start == datetime(2024, 9, 20, 9, 30, tzinfo=UTC)


def test_modelos_ignoram_campos_extras_e_depreciados(meetings_payload, drivers_payload):
    meeting = Meeting.model_validate(meetings_payload[0])
    driver = Driver.model_validate(drivers_payload[0])

    assert not hasattr(meeting, "country_code")
    assert not hasattr(driver, "country_code")
    assert not hasattr(driver, "broadcast_name")


def test_session_sem_is_cancelled_assume_false(sessions_payload):
    item = {k: v for k, v in sessions_payload[0].items() if k != "is_cancelled"}

    assert Session.model_validate(item).is_cancelled is False


def test_lap_aceita_null(laps_payload):
    lap = Lap.model_validate(next(i for i in laps_payload if i["lap_duration"] is None))

    assert lap.lap_duration is None
    assert lap.duration_sector_2 is None


def test_lap_campo_obrigatorio_ausente_levanta_erro():
    with pytest.raises(ValidationError):
        Lap.model_validate({"session_key": 1, "driver_number": 1})


def test_modelo_e_imutavel(sample_laps):
    with pytest.raises(ValidationError):
        sample_laps[0].lap_duration = 1.0


def _entry(lap_duration: float) -> FastestLapEntry:
    return FastestLapEntry(
        position=1,
        driver_number=1,
        driver_name="Max VERSTAPPEN",
        name_acronym="VER",
        lap_duration=lap_duration,
        lap_number=2,
        session_name="Qualifying",
        circuit="Singapore",
    )


@pytest.mark.parametrize(
    ("duration", "expected"),
    [
        (92.456, "1:32.456"),
        (59.9, "0:59.900"),
        (60.0, "1:00.000"),
        (89.9996, "1:30.000"),
        (125.07, "2:05.070"),
    ],
)
def test_lap_time_formatted(duration, expected):
    assert _entry(duration).lap_time_formatted == expected
