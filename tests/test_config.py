import importlib.util
import sys
from pathlib import Path

import pytest
from pydantic import ValidationError


CONFIG_PATH = Path(__file__).resolve().parents[1] / "config.py"


@pytest.fixture
def load_config(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    module_name = "config_under_test"

    def load():
        sys.modules.pop(module_name, None)
        spec = importlib.util.spec_from_file_location(module_name, CONFIG_PATH)
        assert spec is not None and spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        sys.modules[module_name] = module
        spec.loader.exec_module(module)
        return module

    yield load
    sys.modules.pop(module_name, None)


@pytest.mark.parametrize(
    ("missing_key", "provided_key"),
    [
        ("GROQ_API_KEY", "DATABASE_URL"),
        ("DATABASE_URL", "GROQ_API_KEY"),
    ],
)
def test_startup_fails_when_required_environment_variable_is_missing(
    load_config, monkeypatch, missing_key, provided_key
):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setenv(provided_key, "test-value")

    with pytest.raises(ValidationError) as error:
        load_config()

    assert any(missing_key in item["loc"] for item in error.value.errors())


@pytest.mark.parametrize(
    ("missing_key", "provided_key", "empty_value"),
    [
        ("GROQ_API_KEY", "DATABASE_URL", ""),
        ("DATABASE_URL", "GROQ_API_KEY", ""),
        ("GROQ_API_KEY", "DATABASE_URL", "   "),
        ("DATABASE_URL", "GROQ_API_KEY", "   "),
    ],
)
def test_startup_fails_when_required_environment_variable_is_blank(
    load_config, monkeypatch, missing_key, provided_key, empty_value
):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setenv(missing_key, empty_value)
    monkeypatch.setenv(provided_key, "test-value")

    with pytest.raises(ValidationError) as error:
        load_config()

    assert any(missing_key in item["loc"] for item in error.value.errors())


def test_settings_read_environment_and_hide_secrets_from_repr(
    load_config, monkeypatch
):
    groq_secret = "test-groq-secret"
    database_secret = "postgresql://test-user:test-password@localhost/test_db"
    monkeypatch.setenv("GROQ_API_KEY", groq_secret)
    monkeypatch.setenv("DATABASE_URL", database_secret)

    settings = load_config().settings

    assert settings.groq_api_key.get_secret_value() == groq_secret
    assert settings.database_url.get_secret_value() == database_secret
    assert groq_secret not in repr(settings)
    assert database_secret not in repr(settings)
    assert "test-password" not in repr(settings)


def test_settings_load_dotenv_and_environment_overrides_it(
    load_config, monkeypatch, tmp_path
):
    (tmp_path / ".env").write_text(
        "GROQ_API_KEY=dotenv-groq-secret\n"
        "DATABASE_URL=postgresql://dotenv-user:dotenv-password@localhost/test_db\n",
        encoding="utf-8",
    )
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setenv("GROQ_API_KEY", "environment-groq-secret")

    settings = load_config().settings

    assert settings.groq_api_key.get_secret_value() == "environment-groq-secret"
    assert (
        settings.database_url.get_secret_value()
        == "postgresql://dotenv-user:dotenv-password@localhost/test_db"
    )
