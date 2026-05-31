"""Uygulama yapılandırma ayarları."""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    """Ortam değişkenlerinden okunan merkezi yapılandırma."""

    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Database (SQLite varsayılan - Docker/PostgreSQL için .env'den değiştirin)
    database_url: str = f"sqlite:///{BASE_DIR / 'data' / 'fabrika.db'}"

    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_reload: bool = True
    api_title: str = "Akıllı Fabrika Analitik API"
    api_version: str = "1.0.0"

    # Logging
    log_level: str = "INFO"
    log_dir: Path = BASE_DIR / "logs"

    # ML Model
    model_path: Path = BASE_DIR / "models" / "failure_predictor.pkl"

    # Production simulation defaults
    simulation_record_count: int = 10_000
    machine_count: int = 12
    operator_count: int = 30

    # OEE constants
    ideal_cycle_time_minutes: float = 0.5
    planned_production_time_minutes: float = 480.0


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
