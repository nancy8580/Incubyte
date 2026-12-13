import os

import pytest
from pydantic import ValidationError

from app.core.config import Settings


def test_settings_require_a_secret_key_when_env_file_is_disabled(monkeypatch):
    # Settings names are case-insensitive, so remove every spelling from the host environment.
    for env_name in tuple(os.environ):
        if env_name.casefold() == "secret_key":
            monkeypatch.delenv(env_name)
    with pytest.raises(ValidationError, match="secret_key"):
        Settings(_env_file=None, database_url="sqlite:///:memory:")


def test_settings_reject_a_short_jwt_secret():
    with pytest.raises(ValidationError, match="secret_key"):
        Settings(
            _env_file=None,
            database_url="sqlite:///:memory:",
            secret_key="too-short",
        )


def test_settings_accept_a_long_enough_jwt_secret():
    settings = Settings(
        _env_file=None,
        database_url="sqlite:///:memory:",
        secret_key="a-long-enough-test-secret-key-value",
    )

    assert len(settings.secret_key) >= 32
