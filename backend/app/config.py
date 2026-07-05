from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    app_name: str = "Creator Audience Analytics API"
    api_prefix: str = "/api/v1"
    database_url: str = f"sqlite:///{BASE_DIR / 'backend' / 'analytics.db'}"
    sync_source: str = "demo"
    sync_cron_hour: int = 2
    sync_cron_minute: int = 0
    cors_origins: list[str] = ["http://localhost:5173"]
    cors_origin_regex: str = r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$"
    ga4_property_id: str | None = None
    ga4_access_token: str | None = None
    ga4_base_url: str = "https://analyticsdata.googleapis.com/v1beta"

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
