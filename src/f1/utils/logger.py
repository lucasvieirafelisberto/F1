"""Logging estruturado no formato `chave=valor`."""

import logging
import os
from typing import Any

ROOT_LOGGER_NAME = "f1"
"""Nome do logger raiz do pacote; todos os loggers do projeto ficam abaixo dele."""

LOG_FORMAT = "%(asctime)s %(levelname)s %(name)s %(message)s"

# Atributos padrão de um LogRecord; o que não estiver aqui veio do `extra`.
_RESERVED_ATTRS = frozenset(
    vars(logging.LogRecord("", 0, "", 0, "", None, None)).keys()
    | {"message", "asctime", "taskName"}
)


class KeyValueFormatter(logging.Formatter):
    """Formatter que acrescenta os campos do `extra` como `chave=valor`."""

    def format(self, record: logging.LogRecord) -> str:
        """Formata o registro e anexa os campos extras.

        Args:
            record: Registro de log.

        Returns:
            Linha de log formatada.
        """
        base = super().format(record)
        extras: dict[str, Any] = {
            key: value
            for key, value in vars(record).items()
            if key not in _RESERVED_ATTRS and not key.startswith("_")
        }
        if not extras:
            return base
        pairs = " ".join(f"{key}={value!r}" for key, value in sorted(extras.items()))
        return f"{base} {pairs}"


class _F1StreamHandler(logging.StreamHandler):
    """Handler do pacote; o tipo próprio evita registrar o handler duas vezes."""


def _is_configured(root: logging.Logger) -> bool:
    return any(isinstance(h, _F1StreamHandler) for h in root.handlers)


def configure_logging(level: str | None = None) -> logging.Logger:
    """Configura o logger raiz do pacote uma única vez.

    Chamadas seguintes apenas atualizam o nível, sem duplicar handlers.

    Args:
        level: Nível de log. Quando omitido, usa `LOG_LEVEL` ou `INFO`.

    Returns:
        O logger raiz do pacote (`f1`).
    """
    root = logging.getLogger(ROOT_LOGGER_NAME)
    resolved = (level or os.environ.get("LOG_LEVEL") or "INFO").upper()
    root.setLevel(resolved)
    if not _is_configured(root):
        handler = _F1StreamHandler()
        handler.setFormatter(KeyValueFormatter(LOG_FORMAT))
        root.addHandler(handler)
        root.propagate = False
    return root


def get_logger(name: str) -> logging.Logger:
    """Retorna um logger do pacote, garantindo que o logging esteja configurado.

    Args:
        name: Nome do logger, normalmente `__name__`. Nomes fora do pacote
            são colocados abaixo de `f1`.

    Returns:
        Logger configurado com o formato estruturado.

    Example:
        ```python
        logger = get_logger(__name__)
        logger.info("voltas carregadas", extra={"session_key": 9161, "total": 412})
        ```
    """
    root = logging.getLogger(ROOT_LOGGER_NAME)
    if not _is_configured(root):
        configure_logging()
    if name == ROOT_LOGGER_NAME or name.startswith(f"{ROOT_LOGGER_NAME}."):
        return logging.getLogger(name)
    return logging.getLogger(f"{ROOT_LOGGER_NAME}.{name}")
