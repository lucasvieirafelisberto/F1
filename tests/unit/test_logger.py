import logging

import pytest

from f1.utils.logger import (
    ROOT_LOGGER_NAME,
    KeyValueFormatter,
    configure_logging,
    get_logger,
)


@pytest.fixture
def clean_root_logger():
    root = logging.getLogger(ROOT_LOGGER_NAME)
    saved = (list(root.handlers), root.level, root.propagate)
    root.handlers.clear()
    yield root
    root.handlers[:] = saved[0]
    root.setLevel(saved[1])
    root.propagate = saved[2]


def _package_handlers(root: logging.Logger) -> list[logging.Handler]:
    # O pytest também anexa handlers de captura; conta só os do pacote.
    return [h for h in root.handlers if isinstance(h.formatter, KeyValueFormatter)]


def _record(**extra) -> logging.LogRecord:
    record = logging.LogRecord("f1.test", logging.INFO, __file__, 1, "msg", None, None)
    for key, value in extra.items():
        setattr(record, key, value)
    return record


def test_formatter_com_extra_anexa_chave_valor_ordenado():
    formatter = KeyValueFormatter("%(levelname)s %(message)s")

    line = formatter.format(_record(session_key=9161, endpoint="laps"))

    assert line == "INFO msg endpoint='laps' session_key=9161"


def test_formatter_sem_extra_mantem_mensagem():
    formatter = KeyValueFormatter("%(levelname)s %(message)s")

    assert formatter.format(_record()) == "INFO msg"


def test_configure_logging_chamado_duas_vezes_nao_duplica_handler(
    clean_root_logger,
):
    configure_logging("DEBUG")
    configure_logging("WARNING")

    assert len(_package_handlers(clean_root_logger)) == 1
    assert clean_root_logger.level == logging.WARNING
    assert clean_root_logger.propagate is False


def test_configure_logging_sem_nivel_usa_variavel_de_ambiente(
    clean_root_logger, monkeypatch
):
    monkeypatch.setenv("LOG_LEVEL", "error")

    configure_logging()

    assert clean_root_logger.level == logging.ERROR


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("f1", "f1"),
        ("f1.domain.services", "f1.domain.services"),
        ("externo", "f1.externo"),
    ],
)
def test_get_logger_retorna_logger_abaixo_do_pacote(clean_root_logger, name, expected):
    logger = get_logger(name)

    assert logger.name == expected
    assert len(_package_handlers(clean_root_logger)) == 1
