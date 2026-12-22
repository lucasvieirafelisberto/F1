"""Leitura e validação das configurações a partir de variáveis de ambiente."""

import os
from collections.abc import Mapping
from dataclasses import dataclass

MIN_YEAR = 2023
"""Primeira temporada com dados disponíveis na OpenF1 API."""

_DEFAULT_TIMEOUT = 30.0
_DEFAULT_TOP_N = 5
_DEFAULT_LOG_LEVEL = "INFO"
_VALID_LOG_LEVELS = frozenset({"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"})


@dataclass(frozen=True)
class Settings:
    """Configurações da aplicação.

    Attributes:
        base_url: URL base da OpenF1 API (sem barra final).
        request_timeout: Timeout das requisições HTTP, em segundos.
        default_year: Temporada selecionada por padrão no dashboard.
        top_n_laps: Quantidade padrão de voltas exibidas no ranking.
        log_level: Nível de log (`DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`).
    """

    base_url: str
    request_timeout: float
    default_year: int
    top_n_laps: int
    log_level: str


def _parse_number[T: (int, float)](
    env: Mapping[str, str], key: str, default: T, kind: type[T]
) -> T:
    raw = env.get(key, "").strip()
    if not raw:
        return default
    try:
        return kind(raw)
    except ValueError as exc:
        msg = f"{key} deve ser um número ({kind.__name__}), recebido: {raw!r}"
        raise ValueError(msg) from exc


def load_settings(env: Mapping[str, str] | None = None) -> Settings:
    """Carrega e valida as configurações.

    Args:
        env: Mapeamento com as variáveis. Quando omitido, usa `os.environ`.
            Útil para injetar valores nos testes.

    Returns:
        Configurações validadas.

    Raises:
        ValueError: Se `OPENF1_BASE_URL` estiver ausente ou se algum valor for
            inválido (timeout ≤ 0, ano anterior a 2023, N ≤ 0 ou nível de log
            desconhecido).
    """
    source = os.environ if env is None else env

    base_url = source.get("OPENF1_BASE_URL", "").strip().rstrip("/")
    if not base_url:
        msg = "OPENF1_BASE_URL é obrigatória (veja o arquivo .env.example)"
        raise ValueError(msg)

    timeout = _parse_number(source, "REQUEST_TIMEOUT_SECONDS", _DEFAULT_TIMEOUT, float)
    if timeout <= 0:
        msg = f"REQUEST_TIMEOUT_SECONDS deve ser maior que 0, recebido: {timeout}"
        raise ValueError(msg)

    default_year = _parse_number(source, "DEFAULT_YEAR", MIN_YEAR, int)
    if default_year < MIN_YEAR:
        msg = f"DEFAULT_YEAR deve ser >= {MIN_YEAR}, recebido: {default_year}"
        raise ValueError(msg)

    top_n = _parse_number(source, "TOP_N_LAPS", _DEFAULT_TOP_N, int)
    if top_n <= 0:
        msg = f"TOP_N_LAPS deve ser maior que 0, recebido: {top_n}"
        raise ValueError(msg)

    log_level = source.get("LOG_LEVEL", "").strip().upper() or _DEFAULT_LOG_LEVEL
    if log_level not in _VALID_LOG_LEVELS:
        msg = f"LOG_LEVEL inválido: {log_level!r}"
        raise ValueError(msg)

    return Settings(
        base_url=base_url,
        request_timeout=timeout,
        default_year=default_year,
        top_n_laps=top_n,
        log_level=log_level,
    )
