from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration."""

    app_name: str = "Alfa Platform"
    app_env: Literal["development", "testing", "production"] = "development"
    log_level: str = "INFO"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @property
    def debug(self) -> bool:
        """Enable debug mode only during development."""

        return self.app_env == "development"


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings."""

    return Settings()
