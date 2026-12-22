"""Cliente HTTP da OpenF1 com retry, timeout e logging."""

import logging
import time
from typing import Any

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from f1.ingestion import OpenF1Error
from f1.utils.logger import get_logger

RETRY_STATUS = (429, 500, 502, 503, 504)
"""Códigos HTTP que disparam nova tentativa."""

_HTTP_NOT_FOUND = 404


def build_session(retries: int = 3, backoff_factor: float = 0.5) -> requests.Session:
    """Cria uma `requests.Session` com retry exponencial para GET.

    Args:
        retries: Número máximo de novas tentativas.
        backoff_factor: Fator do backoff exponencial entre tentativas.

    Returns:
        Sessão configurada para `http://` e `https://`.
    """
    retry = Retry(
        total=retries,
        backoff_factor=backoff_factor,
        status_forcelist=RETRY_STATUS,
        allowed_methods=("GET",),
        respect_retry_after_header=True,
    )
    session = requests.Session()
    adapter = HTTPAdapter(max_retries=retry)
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    return session


class HttpClient:
    """Cliente HTTP mínimo para endpoints que retornam listas JSON.

    Args:
        base_url: URL base da API (ex.: valor de `OPENF1_BASE_URL`).
        timeout: Timeout de cada requisição, em segundos.
        session: Sessão HTTP injetada. Por padrão, usa `build_session()`.
        logger: Logger opcional.
    """

    def __init__(
        self,
        base_url: str,
        timeout: float,
        session: requests.Session | None = None,
        logger: logging.Logger | None = None,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout
        self._session = session or build_session()
        self._logger = logger or get_logger(__name__)

    def get_json(
        self, endpoint: str, params: dict[str, Any] | None = None
    ) -> list[dict[str, Any]]:
        """Faz um GET e devolve a lista JSON da resposta.

        A OpenF1 responde `404` quando a consulta não tem resultados; nesse
        caso o método devolve uma lista vazia.

        Args:
            endpoint: Nome do endpoint (ex.: `laps`).
            params: Parâmetros de query string.

        Returns:
            Lista de objetos JSON.

        Raises:
            OpenF1Error: Em caso de timeout, falha de conexão, erro HTTP
                (exceto 404) ou resposta que não seja uma lista JSON.
        """
        url = f"{self._base_url}/{endpoint.lstrip('/')}"
        log_ctx: dict[str, Any] = {"endpoint": endpoint, "params": params or {}}
        start = time.perf_counter()
        try:
            response = self._session.get(url, params=params, timeout=self._timeout)
        except requests.Timeout as exc:
            self._log_failure(log_ctx, start, "timeout")
            msg = f"Tempo esgotado ao consultar a OpenF1 ({endpoint})."
            raise OpenF1Error(msg) from exc
        except requests.RequestException as exc:
            self._log_failure(log_ctx, start, type(exc).__name__)
            msg = f"Falha de conexão com a OpenF1 ({endpoint})."
            raise OpenF1Error(msg) from exc

        log_ctx["status"] = response.status_code
        log_ctx["duration_ms"] = round((time.perf_counter() - start) * 1000)

        if response.status_code == _HTTP_NOT_FOUND:
            self._logger.info("consulta sem resultados", extra=log_ctx)
            return []

        try:
            response.raise_for_status()
        except requests.HTTPError as exc:
            self._logger.error("erro HTTP na OpenF1", extra=log_ctx)
            msg = f"A OpenF1 respondeu com erro {response.status_code} ({endpoint})."
            raise OpenF1Error(msg) from exc

        try:
            payload = response.json()
        except ValueError as exc:
            self._logger.error("resposta não é JSON", extra=log_ctx)
            msg = f"Resposta inválida da OpenF1 ({endpoint})."
            raise OpenF1Error(msg) from exc

        if not isinstance(payload, list):
            self._logger.error("resposta não é uma lista", extra=log_ctx)
            msg = f"Formato inesperado na resposta da OpenF1 ({endpoint})."
            raise OpenF1Error(msg)

        self._logger.info(
            "requisição concluída", extra={**log_ctx, "items": len(payload)}
        )
        return payload

    def _log_failure(self, ctx: dict[str, Any], start: float, reason: str) -> None:
        duration_ms = round((time.perf_counter() - start) * 1000)
        self._logger.error(
            "falha na requisição",
            extra={**ctx, "reason": reason, "duration_ms": duration_ms},
        )
