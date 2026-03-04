from functools import lru_cache
from pathlib import Path
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables.

    Using a settings object instead of hard‑coding values makes it easier
    to run the app in different environments (local, Docker, CI, etc.).
    """

    app_name: str = Field(default="Address Book API")
    environment: str = Field(default="local")

    # Database
    sqlite_db_path: Path = Field(default=Path("address_book.sqlite3"))

    # API
    api_v1_prefix: str = Field(default="/api/v1")

    # Geospatial
    default_search_radius_km: float = Field(default=5.0, gt=0)

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="APP_",
        extra="ignore",
    )

    @property
    def database_url(self) -> str:
        # Using a property keeps call‑sites simple and hides the exact
        # connection string format.
        return f"sqlite:///{self.sqlite_db_path}"


@lru_cache
def get_settings() -> Settings:
    """FastAPI dependency hook for settings.

    lru_cache ensures the settings object is created once per process.
    """

    return Settings()


