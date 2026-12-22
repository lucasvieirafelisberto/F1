"""Serviço de aplicação que orquestra repositórios e processamento."""

import logging
from collections.abc import Iterable

from f1.domain.models import Driver, FastestLapEntry, Lap, Meeting, Session
from f1.domain.repositories import DriverRepo, LapRepo, MeetingRepo, SessionRepo
from f1.processing.lap_processor import compute_top_n_laps, filter_valid_laps
from f1.utils.logger import get_logger


class F1DashboardService:
    """Casos de uso do dashboard: listar circuitos e montar o ranking de voltas.

    O serviço depende apenas das abstrações de repositório; não conhece HTTP
    nem Streamlit.

    Args:
        meetings: Repositório de meetings.
        sessions: Repositório de sessões.
        laps: Repositório de voltas.
        drivers: Repositório de pilotos.
        logger: Logger opcional; por padrão usa o logger do módulo.

    Example:
        ```python
        service = F1DashboardService(meeting_repo, session_repo, lap_repo, driver_repo)
        meeting = service.list_circuits(2024)[0]
        top5 = service.get_top_laps(meeting.meeting_key, n=5)
        ```
    """

    def __init__(
        self,
        meetings: MeetingRepo,
        sessions: SessionRepo,
        laps: LapRepo,
        drivers: DriverRepo,
        logger: logging.Logger | None = None,
    ) -> None:
        self._meetings = meetings
        self._sessions = sessions
        self._laps = laps
        self._drivers = drivers
        self._logger = logger or get_logger(__name__)

    def list_circuits(self, year: int) -> list[Meeting]:
        """Lista os meetings de uma temporada em ordem cronológica.

        Args:
            year: Temporada (a partir de 2023).

        Returns:
            Meetings ordenados por `date_start`.
        """
        meetings = sorted(self._meetings.list_by_year(year), key=lambda m: m.date_start)
        self._logger.info(
            "circuitos listados", extra={"year": year, "total": len(meetings)}
        )
        return meetings

    def list_sessions(
        self, meeting_key: int, session_types: Iterable[str] | None = None
    ) -> list[Session]:
        """Lista as sessões não canceladas de um meeting.

        Args:
            meeting_key: Identificador do meeting.
            session_types: Tipos de sessão aceitos (ex.: `{"Race", "Qualifying"}`).
                Compara com `session_type` e com `session_name`. `None` aceita todos.

        Returns:
            Sessões filtradas, em ordem cronológica.
        """
        allowed = set(session_types) if session_types is not None else None
        sessions = [
            s
            for s in self._sessions.list_by_meeting(meeting_key)
            if not s.is_cancelled
            and (
                allowed is None
                or s.session_type in allowed
                or s.session_name in allowed
            )
        ]
        return sorted(sessions, key=lambda s: s.date_start)

    def get_top_laps(
        self,
        meeting_key: int,
        *,
        n: int,
        session_types: Iterable[str] | None = None,
        circuit: str | None = None,
    ) -> list[FastestLapEntry]:
        """Monta o ranking das `n` voltas mais rápidas de um meeting.

        Args:
            meeting_key: Identificador do meeting.
            n: Quantidade de voltas no ranking.
            session_types: Tipos de sessão considerados. `None` considera todos.
            circuit: Nome do circuito exibido no ranking. Por padrão, usa
                `"Meeting <meeting_key>"`.

        Returns:
            Ranking com até `n` voltas. Lista vazia se não houver voltas válidas.

        Raises:
            ValueError: Se `n` for menor ou igual a zero.
        """
        if n <= 0:
            msg = f"n deve ser maior que 0, recebido: {n}"
            raise ValueError(msg)

        sessions = self.list_sessions(meeting_key, session_types)
        all_laps: list[Lap] = []
        all_drivers: list[Driver] = []
        for session in sessions:
            all_laps.extend(self._laps.list_by_session(session.session_key))
            all_drivers.extend(self._drivers.list_by_session(session.session_key))

        valid_laps = filter_valid_laps(all_laps)
        top = compute_top_n_laps(
            valid_laps,
            all_drivers,
            sessions,
            circuit=circuit or f"Meeting {meeting_key}",
            n=n,
        )
        self._logger.info(
            "ranking calculado",
            extra={
                "meeting_key": meeting_key,
                "sessions": len(sessions),
                "laps": len(all_laps),
                "valid_laps": len(valid_laps),
                "top": len(top),
            },
        )
        return top
