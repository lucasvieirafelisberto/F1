"""Dashboard Streamlit: as voltas mais rápidas por circuito.

É o *composition root* da aplicação: o único lugar que liga configuração,
cliente HTTP, repositórios e serviço. Execute com:

```bash
poetry run streamlit run src/f1/dashboard.py
```
"""

from collections.abc import Sequence
from datetime import UTC, datetime

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from f1.domain.models import FastestLapEntry, Meeting
from f1.domain.services import F1DashboardService
from f1.ingestion import OpenF1Error
from f1.ingestion.http_client import HttpClient
from f1.ingestion.openf1_client import (
    OpenF1DriverRepo,
    OpenF1LapRepo,
    OpenF1MeetingRepo,
    OpenF1SessionRepo,
)
from f1.utils.config import MIN_YEAR, Settings, load_settings
from f1.utils.logger import configure_logging, get_logger

# Atenção: este arquivo roda como script do Streamlit, que exibe na página toda
# string solta ("magic"). Documente constantes com comentários, não com strings.

# Tipos de sessão (`session_type`) oferecidos no filtro.
SESSION_TYPES = ("Practice", "Qualifying", "Race")

DEFAULT_BAR_COLOUR = "#888888"
CACHE_TTL_SECONDS = 3600

TABLE_COLUMNS = ("Posição", "Piloto", "Equipe", "Tempo", "Volta", "Sessão")


def build_service(settings: Settings) -> F1DashboardService:
    """Monta o serviço com as implementações concretas (OpenF1).

    Args:
        settings: Configurações carregadas por `load_settings`.

    Returns:
        Serviço pronto para uso.
    """
    client = HttpClient(settings.base_url, settings.request_timeout)
    return F1DashboardService(
        meetings=OpenF1MeetingRepo(client),
        sessions=OpenF1SessionRepo(client),
        laps=OpenF1LapRepo(client),
        drivers=OpenF1DriverRepo(client),
    )


def available_years(default_year: int, today: datetime | None = None) -> list[int]:
    """Temporadas oferecidas no seletor, da mais recente para a mais antiga.

    Args:
        default_year: Ano padrão da configuração (sempre incluído).
        today: Data de referência; por padrão, agora (UTC).

    Returns:
        Lista de anos a partir de 2023.
    """
    current = (today or datetime.now(UTC)).year
    last = max(current, default_year)
    return list(range(last, MIN_YEAR - 1, -1))


def meeting_label(meeting: Meeting) -> str:
    """Texto exibido no seletor de circuito.

    Args:
        meeting: Meeting a exibir.

    Returns:
        Texto no formato `meeting_name — circuit_short_name`.
    """
    return f"{meeting.meeting_name} — {meeting.circuit_short_name}"


def team_colour_hex(colour: str | None) -> str:
    """Normaliza a cor da equipe para `#RRGGBB`.

    Args:
        colour: Cor no formato `RRGGBB` (com ou sem `#`) ou `None`.

    Returns:
        Cor com `#`, ou uma cor neutra se o valor for vazio ou inválido.
    """
    if not colour:
        return DEFAULT_BAR_COLOUR
    value = colour.strip().lstrip("#")
    if len(value) != 6 or any(c not in "0123456789abcdefABCDEF" for c in value):
        return DEFAULT_BAR_COLOUR
    return f"#{value.upper()}"


def entries_to_table(entries: Sequence[FastestLapEntry]) -> pd.DataFrame:
    """Converte o ranking na tabela exibida no dashboard.

    Args:
        entries: Ranking calculado pelo serviço.

    Returns:
        DataFrame com as colunas de `TABLE_COLUMNS`.
    """
    rows = [
        {
            "Posição": e.position,
            "Piloto": e.driver_name,
            "Equipe": e.team_name or "—",
            "Tempo": e.lap_time_formatted,
            "Volta": e.lap_number,
            "Sessão": e.session_name,
        }
        for e in entries
    ]
    return pd.DataFrame(rows, columns=list(TABLE_COLUMNS))


def entries_to_chart(entries: Sequence[FastestLapEntry]) -> pd.DataFrame:
    """Converte o ranking nos dados do gráfico de barras.

    Args:
        entries: Ranking calculado pelo serviço.

    Returns:
        DataFrame com `Volta` (rótulo único por linha), `Tempo (s)` e `Cor`.
    """
    rows = [
        {
            "Volta": f"{e.position}. {e.name_acronym} ({e.session_name})",
            "Tempo (s)": e.lap_duration,
            "Cor": team_colour_hex(e.team_colour),
        }
        for e in entries
    ]
    return pd.DataFrame(rows, columns=["Volta", "Tempo (s)", "Cor"])


@st.cache_resource
def _get_service(settings: Settings) -> F1DashboardService:
    return build_service(settings)


@st.cache_data(ttl=CACHE_TTL_SECONDS, show_spinner="Buscando circuitos...")
def _cached_circuits(_service: F1DashboardService, year: int) -> list[Meeting]:
    return _service.list_circuits(year)


@st.cache_data(ttl=CACHE_TTL_SECONDS, show_spinner="Buscando voltas...")
def _cached_top_laps(
    _service: F1DashboardService,
    meeting_key: int,
    n: int,
    session_types: tuple[str, ...],
    circuit: str,
) -> list[FastestLapEntry]:
    return _service.get_top_laps(
        meeting_key, n=n, session_types=set(session_types), circuit=circuit
    )


def main() -> None:
    """Ponto de entrada do dashboard Streamlit."""
    st.set_page_config(page_title="F1 — Voltas mais rápidas", page_icon="🏎️")
    load_dotenv()
    try:
        settings = load_settings()
    except ValueError as exc:
        st.error(f"Configuração inválida: {exc}")
        st.stop()
    configure_logging(settings.log_level)
    logger = get_logger(__name__)
    service = _get_service(settings)

    st.sidebar.header("Filtros")
    years = available_years(settings.default_year)
    year = st.sidebar.selectbox("Ano", years, index=years.index(settings.default_year))

    try:
        meetings = _cached_circuits(service, year)
    except OpenF1Error as exc:
        logger.error("falha ao listar circuitos", extra={"year": year})
        st.error(str(exc))
        st.stop()

    if not meetings:
        st.info(f"Nenhum circuito encontrado para {year}.")
        st.stop()

    meeting = st.sidebar.selectbox("Circuito", meetings, format_func=meeting_label)
    session_types = st.sidebar.multiselect(
        "Tipos de sessão", SESSION_TYPES, default=list(SESSION_TYPES)
    )
    n = st.sidebar.slider(
        "Quantidade de voltas", min_value=1, max_value=20, value=settings.top_n_laps
    )

    st.title(f"🏁 {meeting.meeting_name}")
    st.caption(
        f"{meeting.circuit_short_name} · {meeting.country_name} · {meeting.year}"
    )

    if not session_types:
        st.info("Selecione ao menos um tipo de sessão.")
        st.stop()

    try:
        entries = _cached_top_laps(
            service,
            meeting.meeting_key,
            n,
            tuple(sorted(session_types)),
            meeting.circuit_short_name,
        )
    except OpenF1Error as exc:
        logger.error(
            "falha ao calcular ranking", extra={"meeting_key": meeting.meeting_key}
        )
        st.error(str(exc))
        st.stop()

    if not entries:
        st.info("Ainda não há voltas válidas para este circuito e filtros.")
        st.stop()

    st.subheader(f"Top {len(entries)} voltas mais rápidas")
    st.dataframe(entries_to_table(entries), hide_index=True)

    chart = entries_to_chart(entries)
    st.bar_chart(
        chart, x="Volta", y="Tempo (s)", color="Cor", horizontal=True, sort=False
    )


if __name__ == "__main__":
    main()
