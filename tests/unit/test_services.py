import logging

import pytest

from f1.domain.models import Driver, Lap, Meeting, Session
from f1.domain.repositories import DriverRepo, LapRepo, MeetingRepo, SessionRepo
from f1.domain.services import F1DashboardService


class FakeMeetingRepo(MeetingRepo):
    def __init__(self, meetings: list[Meeting]) -> None:
        self.meetings = meetings
        self.calls: list[int] = []

    def list_by_year(self, year: int) -> list[Meeting]:
        self.calls.append(year)
        return [m for m in self.meetings if m.year == year]


class FakeSessionRepo(SessionRepo):
    def __init__(self, sessions: list[Session]) -> None:
        self.sessions = sessions

    def list_by_meeting(self, meeting_key: int) -> list[Session]:
        return [s for s in self.sessions if s.meeting_key == meeting_key]


class FakeLapRepo(LapRepo):
    def __init__(self, laps: list[Lap]) -> None:
        self.laps = laps
        self.calls: list[int] = []

    def list_by_session(self, session_key: int) -> list[Lap]:
        self.calls.append(session_key)
        return [lap for lap in self.laps if lap.session_key == session_key]


class FakeDriverRepo(DriverRepo):
    def __init__(self, drivers: list[Driver]) -> None:
        self.drivers = drivers
        self.calls: list[int] = []

    def list_by_session(self, session_key: int) -> list[Driver]:
        self.calls.append(session_key)
        return [d for d in self.drivers if d.session_key == session_key]


@pytest.fixture
def repos(sample_meetings, sample_sessions, sample_laps, sample_drivers):
    return (
        FakeMeetingRepo(sample_meetings),
        FakeSessionRepo(sample_sessions),
        FakeLapRepo(sample_laps),
        FakeDriverRepo(sample_drivers),
    )


@pytest.fixture
def service(repos):
    return F1DashboardService(*repos, logger=logging.getLogger("f1.test"))


def test_list_circuits_ordena_por_data(service, repos):
    meetings = service.list_circuits(2024)

    assert [m.meeting_key for m in meetings] == [1001, 1000, 1002]
    assert repos[0].calls == [2024]


def test_list_circuits_ano_sem_dados_retorna_vazio(service):
    assert service.list_circuits(2025) == []


def test_list_sessions_ignora_canceladas_e_ordena(service):
    sessions = service.list_sessions(1000)

    assert [s.session_key for s in sessions] == [9001, 9002]


def test_get_top_laps_todas_as_sessoes(service, repos):
    top = service.get_top_laps(1000, n=5, circuit="Singapore")

    assert [e.name_acronym for e in top] == ["NOR", "VER", "LEC", "NOR", "#44"]
    assert top[0].circuit == "Singapore"
    # Treino cancelado (9000) não é consultado.
    assert repos[2].calls == [9001, 9002]
    assert repos[3].calls == [9001, 9002]


@pytest.mark.parametrize(
    ("session_types", "expected_sessions"),
    [
        ({"Race"}, {"Race"}),
        ({"Qualifying"}, {"Qualifying"}),
        (["Race", "Qualifying"], {"Race", "Qualifying"}),
    ],
)
def test_get_top_laps_filtra_por_tipo_de_sessao(
    service, session_types, expected_sessions
):
    top = service.get_top_laps(1000, n=10, session_types=session_types)

    assert {e.session_name for e in top} == expected_sessions


def test_get_top_laps_filtro_aceita_nome_da_sessao(repos, sample_sessions):
    race = next(s for s in sample_sessions if s.session_key == 9002)
    sprint = race.model_copy(update={"session_name": "Sprint"})
    meetings, _, laps, drivers = repos
    service = F1DashboardService(meetings, FakeSessionRepo([sprint]), laps, drivers)

    top = service.get_top_laps(1000, n=10, session_types={"Sprint"})

    assert [e.driver_number for e in top] == [4, 44, 1]
    assert {e.session_name for e in top} == {"Sprint"}


def test_get_top_laps_somente_tipo_cancelado_retorna_vazio(service, repos):
    top = service.get_top_laps(1000, n=5, session_types={"Practice"})

    assert top == []
    assert repos[2].calls == []


def test_get_top_laps_sem_circuito_usa_meeting_key(service):
    top = service.get_top_laps(1000, n=1)

    assert top[0].circuit == "Meeting 1000"


@pytest.mark.parametrize("n", [0, -2])
def test_get_top_laps_n_invalido_levanta_erro(service, repos, n):
    with pytest.raises(ValueError, match="n deve ser maior que 0"):
        service.get_top_laps(1000, n=n)
    assert repos[2].calls == []


def test_servico_sem_logger_usa_logger_padrao(repos):
    service = F1DashboardService(*repos)

    assert service.list_circuits(2024)
