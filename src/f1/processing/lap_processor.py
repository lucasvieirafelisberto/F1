"""Filtro e ranking de voltas. Funções puras, sem I/O."""

from collections.abc import Iterable
from datetime import UTC, datetime

from f1.domain.models import Driver, FastestLapEntry, Lap, Session

# Voltas sem horário de início vão para o fim em caso de empate no tempo.
_MAX_DATE = datetime.max.replace(tzinfo=UTC)


def filter_valid_laps(laps: Iterable[Lap]) -> list[Lap]:
    """Descarta as voltas que não servem para o ranking.

    São descartadas as voltas sem tempo (`lap_duration` nulo), com tempo
    menor ou igual a zero e as voltas de saída do pit.

    Args:
        laps: Voltas brutas.

    Returns:
        Voltas válidas, na ordem original.
    """
    return [
        lap
        for lap in laps
        if lap.lap_duration is not None
        and lap.lap_duration > 0
        and not lap.is_pit_out_lap
    ]


def _sort_key(lap: Lap) -> tuple[float, datetime, int, int, int]:
    date = lap.date_start or _MAX_DATE
    if date.tzinfo is None:
        date = date.replace(tzinfo=UTC)
    # lap_duration nunca é None aqui: as voltas já passaram por filter_valid_laps.
    duration = lap.lap_duration if lap.lap_duration is not None else float("inf")
    return (duration, date, lap.session_key, lap.driver_number, lap.lap_number)


def compute_top_n_laps(
    laps: Iterable[Lap],
    drivers: Iterable[Driver],
    sessions: Iterable[Session],
    *,
    circuit: str,
    n: int,
) -> list[FastestLapEntry]:
    """Monta o ranking das `n` voltas mais rápidas.

    Cada volta é ligada ao piloto pela chave `(session_key, driver_number)` e
    à sessão por `session_key`. A ordenação é crescente por `lap_duration`,
    com desempate pelo horário de início da volta (`date_start`).

    Args:
        laps: Voltas já filtradas por `filter_valid_laps`. Voltas sem tempo
            são ignoradas.
        drivers: Pilotos das sessões envolvidas.
        sessions: Sessões envolvidas.
        circuit: Nome do circuito exibido em cada linha.
        n: Quantidade máxima de voltas no ranking.

    Returns:
        Até `n` entradas, com `position` de 1 a n. Piloto sem cadastro na
        sessão aparece como `#<driver_number>`.

    Raises:
        ValueError: Se `n` for menor ou igual a zero.

    Example:
        ```python
        top = compute_top_n_laps(
            filter_valid_laps(laps), drivers, sessions, circuit="Singapore", n=5
        )
        print(top[0].driver_name, top[0].lap_time_formatted)
        ```
    """
    if n <= 0:
        msg = f"n deve ser maior que 0, recebido: {n}"
        raise ValueError(msg)

    drivers_by_key = {(d.session_key, d.driver_number): d for d in drivers}
    sessions_by_key = {s.session_key: s for s in sessions}
    ranked = sorted(
        (lap for lap in laps if lap.lap_duration is not None), key=_sort_key
    )[:n]

    entries: list[FastestLapEntry] = []
    for position, lap in enumerate(ranked, start=1):
        driver = drivers_by_key.get((lap.session_key, lap.driver_number))
        session = sessions_by_key.get(lap.session_key)
        fallback = f"#{lap.driver_number}"
        entries.append(
            FastestLapEntry(
                position=position,
                driver_number=lap.driver_number,
                driver_name=driver.full_name if driver else fallback,
                name_acronym=driver.name_acronym if driver else fallback,
                team_name=driver.team_name if driver else None,
                team_colour=driver.team_colour if driver else None,
                lap_duration=lap.lap_duration,
                lap_number=lap.lap_number,
                session_name=(
                    session.session_name if session else f"Sessão {lap.session_key}"
                ),
                circuit=circuit,
            )
        )
    return entries
