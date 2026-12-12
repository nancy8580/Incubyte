"""Environment-backed application settings."""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    """Runtime configuration loaded from environment variables or root .env."""

    database_url: str = f"sqlite:///{(PROJECT_ROOT / 'backend' / 'event_ticketing.db').as_posix()}"
    secret_key: str = "development-only-change-me"

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )


@lru_cache
def get_settings() -> Settings:
    """Return cached settings so the app uses one consistent configuration."""
    return Settings()
