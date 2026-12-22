"""Executa o dashboard com o `AppTest` do Streamlit e a OpenF1 simulada."""

from pathlib import Path
from typing import Any

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from f1.ingestion import OpenF1Error
from f1.ingestion.http_client import HttpClient

APP_PATH = Path(__file__).parents[2] / "src" / "f1" / "dashboard.py"
APP_TIMEOUT = 60

# Ordem do seletor de circuitos (por data): Japão, Singapura, Abu Dhabi.
SINGAPORE_INDEX = 1


@pytest.fixture(autouse=True)
def app_env(monkeypatch):
    env = {
        "OPENF1_BASE_URL": "https://openf1.test/v1",
        "REQUEST_TIMEOUT_SECONDS": "5",
        "DEFAULT_YEAR": "2024",
        "TOP_N_LAPS": "5",
        "LOG_LEVEL": "WARNING",
    }
    for key, value in env.items():
        monkeypatch.setenv(key, value)
    st.cache_data.clear()
    st.cache_resource.clear()
    yield
    st.cache_data.clear()
    st.cache_resource.clear()


@pytest.fixture
def fake_api(mocker, meetings_payload, sessions_payload, laps_payload, drivers_payload):
    data = {
        "meetings": meetings_payload,
        "sessions": sessions_payload,
        "laps": laps_payload,
        "drivers": drivers_payload,
    }

    def get_json(self, endpoint: str, params: dict[str, Any] | None = None):
        params = params or {}
        return [
            item
            for item in data[endpoint]
            if all(item.get(key) == value for key, value in params.items())
        ]

    return mocker.patch.object(
        HttpClient, "get_json", autospec=True, side_effect=get_json
    )


def _run() -> AppTest:
    return AppTest.from_file(str(APP_PATH), default_timeout=APP_TIMEOUT).run()


def test_dashboard_circuito_sem_voltas_mostra_info(fake_api):
    at = _run()

    assert not at.exception
    assert at.title[0].value == "🏁 Japanese Grand Prix"
    assert "Ainda não há voltas" in at.info[0].value


def test_dashboard_mostra_top5_do_circuito(fake_api):
    at = _run()

    at.sidebar.selectbox[1].select_index(SINGAPORE_INDEX).run()

    assert not at.exception
    assert at.title[0].value == "🏁 Singapore Grand Prix"
    table = at.dataframe[0].value
    assert list(table["Piloto"]) == [
        "Lando NORRIS",
        "Max VERSTAPPEN",
        "Charles LECLERC",
        "Lando NORRIS",
        "#44",
    ]
    assert table["Tempo"].iloc[0] == "1:29.950"


def test_dashboard_filtro_de_sessao_e_n(fake_api):
    at = _run()
    at.sidebar.selectbox[1].select_index(SINGAPORE_INDEX)
    at.sidebar.multiselect[0].set_value(["Race"])
    at.sidebar.slider[0].set_value(2).run()

    table = at.dataframe[0].value
    assert list(table["Sessão"]) == ["Race", "Race"]
    assert list(table["Piloto"]) == ["Lando NORRIS", "#44"]


def test_dashboard_sem_tipo_de_sessao_mostra_info(fake_api):
    at = _run()

    at.sidebar.multiselect[0].set_value([]).run()

    assert "Selecione ao menos um tipo" in at.info[0].value


def test_dashboard_erro_da_api_mostra_mensagem(mocker):
    mocker.patch.object(
        HttpClient, "get_json", side_effect=OpenF1Error("A OpenF1 está fora do ar.")
    )

    at = _run()

    assert at.error[0].value == "A OpenF1 está fora do ar."


def test_dashboard_erro_ao_buscar_voltas_mostra_mensagem(fake_api):
    original = fake_api.side_effect

    def failing_laps(self, endpoint, params=None):
        if endpoint == "laps":
            raise OpenF1Error("Falha ao buscar voltas.")
        return original(self, endpoint, params)

    fake_api.side_effect = failing_laps
    at = _run()

    at.sidebar.selectbox[1].select_index(SINGAPORE_INDEX).run()

    assert at.error[0].value == "Falha ao buscar voltas."
    assert not at.dataframe


def test_dashboard_sem_circuitos_mostra_info(mocker):
    mocker.patch.object(HttpClient, "get_json", return_value=[])

    at = _run()

    assert "Nenhum circuito encontrado para 2024" in at.info[0].value


def test_dashboard_configuracao_invalida_mostra_erro(monkeypatch):
    monkeypatch.setenv("DEFAULT_YEAR", "1999")

    at = _run()

    assert "Configuração inválida" in at.error[0].value


def test_dashboard_nao_exibe_strings_soltas_do_modulo(fake_api):
    # O "magic" do Streamlit renderiza strings soltas do script como Markdown.
    at = _run()

    assert not at.markdown
