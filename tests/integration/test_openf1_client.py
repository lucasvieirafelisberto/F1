import logging

import pytest

from f1.domain.models import Driver, Lap, Meeting, Session
from f1.ingestion import OpenF1Error
from f1.ingestion.http_client import HttpClient
from f1.ingestion.openf1_client import (
    OpenF1DriverRepo,
    OpenF1LapRepo,
    OpenF1MeetingRepo,
    OpenF1SessionRepo,
)

LOGGER_NAME = "tests.openf1"


@pytest.fixture
def http(mocker):
    return mocker.Mock(spec=HttpClient)


@pytest.fixture
def logger():
    return logging.getLogger(LOGGER_NAME)


def test_meeting_repo_envia_ano_e_converte(http, logger, meetings_payload):
    http.get_json.return_value = meetings_payload

    meetings = OpenF1MeetingRepo(http, logger).list_by_year(2024)

    http.get_json.assert_called_once_with("meetings", {"year": 2024})
    assert len(meetings) == 3
    assert all(isinstance(m, Meeting) for m in meetings)


@pytest.mark.parametrize("year", [2020, 2022])
def test_meeting_repo_ano_sem_dados_levanta_erro(http, year):
    with pytest.raises(ValueError, match="2023"):
        OpenF1MeetingRepo(http).list_by_year(year)
    http.get_json.assert_not_called()


def test_session_repo_envia_meeting_key(http, logger, sessions_payload):
    http.get_json.return_value = sessions_payload

    sessions = OpenF1SessionRepo(http, logger).list_by_meeting(1000)

    http.get_json.assert_called_once_with("sessions", {"meeting_key": 1000})
    assert [s.session_key for s in sessions] == [9002, 9001, 9000]
    assert all(isinstance(s, Session) for s in sessions)


def test_lap_repo_envia_session_key(http, logger, laps_payload):
    http.get_json.return_value = laps_payload

    laps = OpenF1LapRepo(http, logger).list_by_session(9001)

    http.get_json.assert_called_once_with("laps", {"session_key": 9001})
    assert len(laps) == len(laps_payload)
    assert all(isinstance(lap, Lap) for lap in laps)


def test_driver_repo_envia_session_key(http, logger, drivers_payload):
    http.get_json.return_value = drivers_payload

    drivers = OpenF1DriverRepo(http, logger).list_by_session(9001)

    http.get_json.assert_called_once_with("drivers", {"session_key": 9001})
    assert drivers[0] == Driver.model_validate(drivers_payload[0])


def test_item_invalido_e_ignorado_com_warning(http, logger, laps_payload, caplog):
    http.get_json.return_value = [{"session_key": 9001}, laps_payload[1]]

    with caplog.at_level(logging.WARNING, logger=LOGGER_NAME):
        laps = OpenF1LapRepo(http, logger).list_by_session(9001)

    assert [lap.lap_number for lap in laps] == [2]
    warning = caplog.records[-1]
    assert warning.levelno == logging.WARNING
    assert warning.endpoint == "laps"
    assert warning.model == "Lap"


def test_repo_propaga_openf1error(http):
    http.get_json.side_effect = OpenF1Error("falhou")

    with pytest.raises(OpenF1Error):
        OpenF1DriverRepo(http).list_by_session(1)
