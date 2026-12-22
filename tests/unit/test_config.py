import pytest

from f1.utils.config import Settings, load_settings

BASE_ENV = {"OPENF1_BASE_URL": "https://openf1.test/v1/"}


def test_load_settings_valores_validos_retorna_settings():
    env = {
        **BASE_ENV,
        "REQUEST_TIMEOUT_SECONDS": "12.5",
        "DEFAULT_YEAR": "2025",
        "TOP_N_LAPS": "10",
        "LOG_LEVEL": "debug",
    }

    settings = load_settings(env)

    assert settings == Settings(
        base_url="https://openf1.test/v1",
        request_timeout=12.5,
        default_year=2025,
        top_n_laps=10,
        log_level="DEBUG",
    )


def test_load_settings_sem_opcionais_usa_padroes():
    settings = load_settings(BASE_ENV)

    assert settings.request_timeout == 30.0
    assert settings.default_year == 2023
    assert settings.top_n_laps == 5
    assert settings.log_level == "INFO"


def test_load_settings_sem_env_le_os_environ(monkeypatch):
    monkeypatch.setenv("OPENF1_BASE_URL", "https://env.test/v1")

    settings = load_settings()

    assert settings.base_url == "https://env.test/v1"


@pytest.mark.parametrize("env", [{}, {"OPENF1_BASE_URL": "   "}])
def test_load_settings_sem_base_url_levanta_erro(env):
    with pytest.raises(ValueError, match="OPENF1_BASE_URL"):
        load_settings(env)


@pytest.mark.parametrize(
    ("key", "value", "match"),
    [
        ("DEFAULT_YEAR", "2022", "DEFAULT_YEAR"),
        ("DEFAULT_YEAR", "abc", "DEFAULT_YEAR"),
        ("TOP_N_LAPS", "0", "TOP_N_LAPS"),
        ("TOP_N_LAPS", "-3", "TOP_N_LAPS"),
        ("TOP_N_LAPS", "2.5", "TOP_N_LAPS"),
        ("REQUEST_TIMEOUT_SECONDS", "0", "REQUEST_TIMEOUT_SECONDS"),
        ("REQUEST_TIMEOUT_SECONDS", "rapido", "REQUEST_TIMEOUT_SECONDS"),
        ("LOG_LEVEL", "VERBOSE", "LOG_LEVEL"),
    ],
)
def test_load_settings_valor_invalido_levanta_erro(key, value, match):
    with pytest.raises(ValueError, match=match):
        load_settings({**BASE_ENV, key: value})
