from datetime import UTC, datetime

import pytest

from f1.domain.models import Lap
from f1.processing.lap_processor import compute_top_n_laps, filter_valid_laps


def _lap(
    duration: float | None,
    *,
    driver: int = 1,
    lap_number: int = 1,
    session_key: int = 9001,
    pit_out: bool | None = False,
    date_start: datetime | None = None,
) -> Lap:
    return Lap(
        session_key=session_key,
        driver_number=driver,
        lap_number=lap_number,
        lap_duration=duration,
        is_pit_out_lap=pit_out,
        date_start=date_start,
    )


@pytest.mark.parametrize(
    "lap",
    [
        _lap(None),
        _lap(0),
        _lap(-1.5),
        _lap(90.0, pit_out=True),
    ],
    ids=["duracao-nula", "duracao-zero", "duracao-negativa", "pit-out"],
)
def test_filter_valid_laps_descarta_volta_invalida(lap):
    assert filter_valid_laps([lap]) == []


@pytest.mark.parametrize("pit_out", [False, None])
def test_filter_valid_laps_mantem_volta_valida(pit_out):
    lap = _lap(90.0, pit_out=pit_out)

    assert filter_valid_laps([lap]) == [lap]


def test_filter_valid_laps_fixture_mantem_seis(sample_laps):
    valid = filter_valid_laps(sample_laps)

    assert [lap.lap_duration for lap in valid] == [
        90.123,
        89.95,
        90.5,
        93.0,
        92.8,
        92.9,
    ]


def test_compute_top_n_laps_ordena_e_junta_piloto_e_sessao(
    sample_laps, sample_drivers, sample_sessions
):
    top = compute_top_n_laps(
        filter_valid_laps(sample_laps),
        sample_drivers,
        sample_sessions,
        circuit="Singapore",
        n=5,
    )

    assert [(e.position, e.name_acronym, e.session_name) for e in top] == [
        (1, "NOR", "Qualifying"),
        (2, "VER", "Qualifying"),
        (3, "LEC", "Qualifying"),
        (4, "NOR", "Race"),
        (5, "#44", "Race"),
    ]
    assert top[0].team_name == "McLaren"
    assert top[0].team_colour == "FF8000"
    assert all(e.circuit == "Singapore" for e in top)


def test_compute_top_n_laps_piloto_ausente_usa_numero(sample_sessions):
    top = compute_top_n_laps(
        [_lap(90.0, driver=44)], [], sample_sessions, circuit="X", n=5
    )

    assert top[0].driver_name == "#44"
    assert top[0].name_acronym == "#44"
    assert top[0].team_name is None
    assert top[0].team_colour is None


def test_compute_top_n_laps_sessao_ausente_usa_chave():
    top = compute_top_n_laps([_lap(90.0, session_key=7)], [], [], circuit="X", n=1)

    assert top[0].session_name == "Sessão 7"


def test_compute_top_n_laps_empate_desempata_por_date_start():
    early = datetime(2024, 9, 21, 13, 0, tzinfo=UTC)
    late = datetime(2024, 9, 21, 13, 5, tzinfo=UTC)
    laps = [
        _lap(90.0, driver=4, date_start=late),
        _lap(90.0, driver=81, date_start=None),
        _lap(90.0, driver=1, date_start=early),
    ]

    top = compute_top_n_laps(laps, [], [], circuit="X", n=3)

    assert [e.driver_number for e in top] == [1, 4, 81]


def test_compute_top_n_laps_aceita_date_start_sem_fuso():
    aware = datetime(2024, 1, 1, 12, 0, tzinfo=UTC)
    naive = datetime(2024, 1, 1, 11, 0)  # sem fuso de propósito: tratado como UTC
    laps = [
        _lap(90.0, driver=4, date_start=aware),
        _lap(90.0, driver=1, date_start=naive),
    ]

    top = compute_top_n_laps(laps, [], [], circuit="X", n=2)

    assert [e.driver_number for e in top] == [1, 4]


def test_compute_top_n_laps_n_maior_que_total_retorna_todas():
    top = compute_top_n_laps([_lap(91.0), _lap(90.0)], [], [], circuit="X", n=10)

    assert [e.position for e in top] == [1, 2]
    assert [e.lap_duration for e in top] == [90.0, 91.0]


def test_compute_top_n_laps_ignora_volta_sem_tempo():
    top = compute_top_n_laps([_lap(None), _lap(90.0)], [], [], circuit="X", n=5)

    assert len(top) == 1


def test_compute_top_n_laps_lista_vazia_retorna_vazio():
    assert compute_top_n_laps([], [], [], circuit="X", n=5) == []


@pytest.mark.parametrize("n", [0, -1])
def test_compute_top_n_laps_n_invalido_levanta_erro(n):
    with pytest.raises(ValueError, match="n deve ser maior que 0"):
        compute_top_n_laps([], [], [], circuit="X", n=n)
