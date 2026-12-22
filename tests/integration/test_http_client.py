import json
import logging

import pytest
import requests

from f1.ingestion import OpenF1Error
from f1.ingestion.http_client import RETRY_STATUS, HttpClient, build_session

BASE_URL = "https://openf1.test/v1"


def _response(status: int, body: object = None, *, raw: bytes | None = None):
    response = requests.Response()
    response.status_code = status
    response.url = f"{BASE_URL}/laps"
    response._content = raw if raw is not None else json.dumps(body).encode()
    return response


@pytest.fixture
def session():
    return requests.Session()


@pytest.fixture
def client(session):
    return HttpClient(
        f"{BASE_URL}/", timeout=7.0, session=session, logger=logging.getLogger("t")
    )


def test_get_json_200_retorna_lista_e_envia_parametros(client, session, mocker):
    get = mocker.patch.object(session, "get", return_value=_response(200, [{"a": 1}]))

    result = client.get_json("/laps", {"session_key": 9161})

    assert result == [{"a": 1}]
    get.assert_called_once_with(
        f"{BASE_URL}/laps", params={"session_key": 9161}, timeout=7.0
    )


def test_get_json_404_retorna_lista_vazia(client, session, mocker):
    body = {"detail": "No results found."}
    mocker.patch.object(session, "get", return_value=_response(404, body))

    assert client.get_json("laps") == []


@pytest.mark.parametrize("status", [400, 500, 503])
def test_get_json_erro_http_levanta_openf1error(client, session, mocker, status):
    mocker.patch.object(session, "get", return_value=_response(status, {}))

    with pytest.raises(OpenF1Error, match=str(status)):
        client.get_json("laps")


def test_get_json_timeout_levanta_openf1error(client, session, mocker):
    mocker.patch.object(session, "get", side_effect=requests.Timeout("lento"))

    with pytest.raises(OpenF1Error, match="Tempo esgotado"):
        client.get_json("laps")


def test_get_json_falha_de_conexao_levanta_openf1error(client, session, mocker):
    error = requests.ConnectionError("dns falhou em host interno")
    mocker.patch.object(session, "get", side_effect=error)

    with pytest.raises(OpenF1Error, match="Falha de conexão") as exc_info:
        client.get_json("laps")
    assert "host interno" not in str(exc_info.value)


def test_get_json_resposta_nao_lista_levanta_openf1error(client, session, mocker):
    mocker.patch.object(session, "get", return_value=_response(200, {"a": 1}))

    with pytest.raises(OpenF1Error, match="Formato inesperado"):
        client.get_json("laps")


def test_get_json_resposta_nao_json_levanta_openf1error(client, session, mocker):
    mocker.patch.object(session, "get", return_value=_response(200, raw=b"<html>"))

    with pytest.raises(OpenF1Error, match="Resposta inválida"):
        client.get_json("laps")


def test_get_json_registra_log_estruturado(client, session, mocker, caplog):
    mocker.patch.object(session, "get", return_value=_response(200, [{}, {}]))

    with caplog.at_level(logging.INFO, logger="t"):
        client.get_json("laps", {"session_key": 1})

    record = caplog.records[-1]
    assert record.endpoint == "laps"
    assert record.status == 200
    assert record.items == 2
    assert isinstance(record.duration_ms, int)


def test_build_session_configura_retry_para_get():
    session = build_session(retries=4, backoff_factor=1.0)

    retry = session.get_adapter("https://openf1.test").max_retries
    assert retry.total == 4
    assert retry.backoff_factor == 1.0
    assert tuple(retry.status_forcelist) == RETRY_STATUS
    assert tuple(retry.allowed_methods) == ("GET",)
    assert session.get_adapter("http://openf1.test").max_retries is retry


def test_http_client_sem_sessao_cria_sessao_padrao():
    client = HttpClient(BASE_URL, timeout=1.0)

    assert isinstance(client._session, requests.Session)
