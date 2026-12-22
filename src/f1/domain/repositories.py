"""Contratos (ABCs) de acesso a dados usados pelos serviços de domínio."""

from abc import ABC, abstractmethod

from f1.domain.models import Driver, Lap, Meeting, Session


class MeetingRepo(ABC):
    """Fonte de meetings (fins de semana de GP)."""

    @abstractmethod
    def list_by_year(self, year: int) -> list[Meeting]:
        """Lista os meetings de uma temporada.

        Args:
            year: Temporada (a partir de 2023).

        Returns:
            Meetings da temporada.
        """


class SessionRepo(ABC):
    """Fonte de sessões de um meeting."""

    @abstractmethod
    def list_by_meeting(self, meeting_key: int) -> list[Session]:
        """Lista as sessões de um meeting.

        Args:
            meeting_key: Identificador do meeting.

        Returns:
            Sessões do meeting.
        """


class LapRepo(ABC):
    """Fonte de voltas de uma sessão."""

    @abstractmethod
    def list_by_session(self, session_key: int) -> list[Lap]:
        """Lista todas as voltas de uma sessão.

        Args:
            session_key: Identificador da sessão.

        Returns:
            Voltas de todos os pilotos da sessão.
        """


class DriverRepo(ABC):
    """Fonte de pilotos inscritos em uma sessão."""

    @abstractmethod
    def list_by_session(self, session_key: int) -> list[Driver]:
        """Lista os pilotos de uma sessão.

        Args:
            session_key: Identificador da sessão.

        Returns:
            Pilotos da sessão.
        """
