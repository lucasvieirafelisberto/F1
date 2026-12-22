"""Repositórios concretos que leem a OpenF1 API via `HttpClient`."""

import logging
from typing import Any

from pydantic import BaseModel, ValidationError

from f1.domain.models import Driver, Lap, Meeting, Session
from f1.domain.repositories import DriverRepo, LapRepo, MeetingRepo, SessionRepo
from f1.ingestion.http_client import HttpClient
from f1.utils.config import MIN_YEAR
from f1.utils.logger import get_logger


def _parse_items[M: BaseModel](
    items: list[dict[str, Any]],
    model: type[M],
    logger: logging.Logger,
    endpoint: str,
) -> list[M]:
    """Converte os itens no modelo, ignorando (com warning) os inválidos."""
    parsed: list[M] = []
    for item in items:
        try:
            parsed.append(model.model_validate(item))
        except ValidationError as exc:
            logger.warning(
                "item inválido ignorado",
                extra={
                    "endpoint": endpoint,
                    "model": model.__name__,
                    "errors": exc.error_count(),
                },
            )
    return parsed


class _OpenF1Repo:
    """Base dos repositórios: guarda o cliente HTTP e o logger."""

    def __init__(
        self, client: HttpClient, logger: logging.Logger | None = None
    ) -> None:
        self._client = client
        self._logger = logger or get_logger(__name__)


class OpenF1MeetingRepo(_OpenF1Repo, MeetingRepo):
    """Meetings lidos do endpoint `meetings`.

    Args:
        client: Cliente HTTP da OpenF1.
        logger: Logger opcional.
    """

    def list_by_year(self, year: int) -> list[Meeting]:
        """Lista os meetings de uma temporada.

        Args:
            year: Temporada (a partir de 2023).

        Returns:
            Meetings da temporada.

        Raises:
            ValueError: Se `year` for anterior a 2023.
            OpenF1Error: Se a consulta à API falhar.
        """
        if year < MIN_YEAR:
            msg = f"A OpenF1 só tem dados a partir de {MIN_YEAR}, recebido: {year}"
            raise ValueError(msg)
        items = self._client.get_json("meetings", {"year": year})
        return _parse_items(items, Meeting, self._logger, "meetings")


class OpenF1SessionRepo(_OpenF1Repo, SessionRepo):
    """Sessões lidas do endpoint `sessions`.

    Args:
        client: Cliente HTTP da OpenF1.
        logger: Logger opcional.
    """

    def list_by_meeting(self, meeting_key: int) -> list[Session]:
        """Lista as sessões de um meeting.

        Args:
            meeting_key: Identificador do meeting.

        Returns:
            Sessões do meeting.

        Raises:
            OpenF1Error: Se a consulta à API falhar.
        """
        items = self._client.get_json("sessions", {"meeting_key": meeting_key})
        return _parse_items(items, Session, self._logger, "sessions")


class OpenF1LapRepo(_OpenF1Repo, LapRepo):
    """Voltas lidas do endpoint `laps`.

    Args:
        client: Cliente HTTP da OpenF1.
        logger: Logger opcional.
    """

    def list_by_session(self, session_key: int) -> list[Lap]:
        """Lista todas as voltas de uma sessão (uma única chamada).

        Args:
            session_key: Identificador da sessão.

        Returns:
            Voltas de todos os pilotos da sessão.

        Raises:
            OpenF1Error: Se a consulta à API falhar.
        """
        items = self._client.get_json("laps", {"session_key": session_key})
        return _parse_items(items, Lap, self._logger, "laps")


class OpenF1DriverRepo(_OpenF1Repo, DriverRepo):
    """Pilotos lidos do endpoint `drivers`.

    Args:
        client: Cliente HTTP da OpenF1.
        logger: Logger opcional.
    """

    def list_by_session(self, session_key: int) -> list[Driver]:
        """Lista os pilotos de uma sessão.

        Args:
            session_key: Identificador da sessão.

        Returns:
            Pilotos da sessão.

        Raises:
            OpenF1Error: Se a consulta à API falhar.
        """
        items = self._client.get_json("drivers", {"session_key": session_key})
        return _parse_items(items, Driver, self._logger, "drivers")
