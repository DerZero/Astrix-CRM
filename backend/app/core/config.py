# ═══════════════════════════════════════════════════════════════
# Astrix-CRM — конфигурация приложения
# backend/app/core/config.py
#
# Читает переменные окружения из .env, типизирует и валидирует
# ═══════════════════════════════════════════════════════════════

from pathlib import Path
from typing import Literal

from pydantic import PostgresDsn, RedisDsn, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# Путь к корню проекта (backend/)
BASE_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    """
    Конфигурация приложения Astrix-CRM.
    
    Все значения читаются из переменных окружения (.env).
    """

    model_config = SettingsConfigDict(
        env_file=f"{BASE_DIR}/.env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ─────────────────────────────────────────────────────────
    # Приложение
    # ─────────────────────────────────────────────────────────
    APP_NAME: str = "Astrix-CRM"
    APP_ENV: Literal["development", "staging", "production"] = "development"
    APP_DEBUG: bool = True
    APP_VERSION: str = "0.1.0"
    APP_HOST: str = "0.0.0.0"
    APP_PORT: int = 8000
    APP_LOG_LEVEL: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"

    # ─────────────────────────────────────────────────────────
    # Безопасность
    # ─────────────────────────────────────────────────────────
    SECRET_KEY: SecretStr
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    ALGORITHM: Literal["HS256", "RS256"] = "HS256"

    # ─────────────────────────────────────────────────────────
    # PostgreSQL
    # ─────────────────────────────────────────────────────────
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str = "astrix_crm"
    POSTGRES_USER: str = "astrix"
    POSTGRES_PASSWORD: SecretStr

    # Async-строка подключения (для SQLAlchemy)
    @property
    def DATABASE_URL(self) -> str:
        return (
            f"postgresql+asyncpg://{self.POSTGRES_USER}:"
            f"{self.POSTGRES_PASSWORD.get_secret_value()}@"
            f"{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/"
            f"{self.POSTGRES_DB}"
        )

    # Sync-строка подключения (для Alembic)
    @property
    def DATABASE_URL_SYNC(self) -> str:
        return (
            f"postgresql://{self.POSTGRES_USER}:"
            f"{self.POSTGRES_PASSWORD.get_secret_value()}@"
            f"{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/"
            f"{self.POSTGRES_DB}"
        )

    # ─────────────────────────────────────────────────────────
    # Redis
    # ─────────────────────────────────────────────────────────
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: SecretStr | None = None

    @property
    def REDIS_URL(self) -> str:
        password_part = f":{self.REDIS_PASSWORD.get_secret_value()}@" if self.REDIS_PASSWORD else ""
        return f"redis://{password_part}{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"

    # ─────────────────────────────────────────────────────────
    # CORS
    # ─────────────────────────────────────────────────────────
    CORS_ORIGINS: str = "http://localhost:3000,http://127.0.0.1:3000"

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]

    # ─────────────────────────────────────────────────────────
    # Rust-модуль
    # ─────────────────────────────────────────────────────────
    PYO3_USE_ABI3_FORWARD_COMPATIBILITY: int = 1


# Глобальный экземпляр настроек
settings = Settings()
