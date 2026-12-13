"""Application settings loaded from environment."""
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="DQB_", extra="ignore")

    app_name: str = "DataBreachShield"
    debug: bool = False
    secret_key: str = "change-me-in-production"
    database_url: str = "sqlite:///./data/databreachshield.db"
    adapter_catalog_dir: str = "/adapters"
    encryption_key: str = ""  # Fernet key; auto-generated if blank
    max_workers: int = 4
    job_poll_interval_seconds: int = 10
    allowed_origins: str = "http://localhost:3000,http://localhost:8080"


@lru_cache
def get_settings() -> Settings:
    return Settings()