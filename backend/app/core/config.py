"""Environment-backed application settings."""

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    """Runtime configuration loaded from environment variables or root .env."""

    database_url: str = f"sqlite:///{(PROJECT_ROOT / 'backend' / 'event_ticketing.db').as_posix()}"
    secret_key: str = Field(min_length=32)
    access_token_expire_minutes: int = 30
    admin_emails: str = ""

    def is_admin_email(self, email: str) -> bool:
        """Check normalized email against comma-separated deployment allowlist."""
        configured = {entry.strip().lower() for entry in self.admin_emails.split(",")}
        return email.strip().lower() in configured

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
