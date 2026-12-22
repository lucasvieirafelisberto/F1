"""Modelos de dados (Pydantic v2) para as respostas da OpenF1 API."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class _F1Model(BaseModel):
    """Base comum: ignora campos desconhecidos e torna as instâncias imutáveis."""

    model_config = ConfigDict(extra="ignore", frozen=True)


class Meeting(_F1Model):
    """Fim de semana de Grande Prêmio ou de testes.

    Attributes:
        meeting_key: Identificador do meeting.
        meeting_name: Nome do evento (ex.: `Singapore Grand Prix`).
        circuit_short_name: Nome curto do circuito (ex.: `Singapore`).
        country_name: País do evento.
        year: Temporada.
        date_start: Início do fim de semana (UTC).
    """

    meeting_key: int
    meeting_name: str
    circuit_short_name: str
    country_name: str
    year: int
    date_start: datetime


class Session(_F1Model):
    """Sessão de um meeting (treino, classificação, sprint ou corrida).

    Attributes:
        session_key: Identificador da sessão.
        meeting_key: Meeting ao qual a sessão pertence.
        session_name: Nome da sessão (ex.: `Qualifying`, `Race`).
        session_type: Tipo da sessão (ex.: `Practice`, `Qualifying`, `Race`).
        date_start: Início da sessão (UTC).
        is_cancelled: Indica se a sessão foi cancelada.
    """

    session_key: int
    meeting_key: int
    session_name: str
    session_type: str
    date_start: datetime
    is_cancelled: bool = False


class Lap(_F1Model):
    """Volta de um piloto em uma sessão.

    Attributes:
        session_key: Sessão da volta.
        driver_number: Número do piloto.
        lap_number: Número da volta na sessão.
        lap_duration: Duração da volta em segundos; `None` se incompleta.
        duration_sector_1: Duração do setor 1 em segundos.
        duration_sector_2: Duração do setor 2 em segundos.
        duration_sector_3: Duração do setor 3 em segundos.
        is_pit_out_lap: Indica se é a volta de saída do pit.
        date_start: Horário de início da volta (UTC).
    """

    session_key: int
    driver_number: int
    lap_number: int
    lap_duration: float | None = None
    duration_sector_1: float | None = None
    duration_sector_2: float | None = None
    duration_sector_3: float | None = None
    is_pit_out_lap: bool | None = None
    date_start: datetime | None = None


class Driver(_F1Model):
    """Piloto inscrito em uma sessão.

    Attributes:
        session_key: Sessão do cadastro.
        driver_number: Número do piloto.
        full_name: Nome completo.
        name_acronym: Sigla de três letras (ex.: `VER`).
        team_name: Equipe.
        team_colour: Cor da equipe em hexadecimal `RRGGBB`, sem `#`.
        headshot_url: URL da foto do piloto.
    """

    session_key: int
    driver_number: int
    full_name: str
    name_acronym: str
    team_name: str | None = None
    team_colour: str | None = None
    headshot_url: str | None = None


class FastestLapEntry(_F1Model):
    """Linha do ranking de voltas mais rápidas.

    Attributes:
        position: Posição no ranking (começa em 1).
        driver_number: Número do piloto.
        driver_name: Nome completo do piloto (ou `#<número>` se desconhecido).
        name_acronym: Sigla do piloto.
        team_name: Equipe do piloto.
        team_colour: Cor da equipe em hexadecimal `RRGGBB`, sem `#`.
        lap_duration: Tempo da volta em segundos.
        lap_number: Número da volta na sessão.
        session_name: Sessão em que a volta foi feita.
        circuit: Nome curto do circuito.
    """

    position: int
    driver_number: int
    driver_name: str
    name_acronym: str
    team_name: str | None = None
    team_colour: str | None = None
    lap_duration: float
    lap_number: int
    session_name: str
    circuit: str

    @property
    def lap_time_formatted(self) -> str:
        """Tempo da volta no formato `M:SS.mmm` (ex.: `1:32.456`)."""
        total_ms = round(self.lap_duration * 1000)
        minutes, rest_ms = divmod(total_ms, 60_000)
        seconds, millis = divmod(rest_ms, 1000)
        return f"{minutes}:{seconds:02d}.{millis:03d}"
