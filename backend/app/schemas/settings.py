# ═══════════════════════════════════════════════════════════════
# Astrix-CRM — схемы системных настроек
# backend/app/schemas/settings.py
# ═══════════════════════════════════════════════════════════════

import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, SecretStr


# ─────────────────────────────────────────────────────────────
# Дефолтные настройки (заводские)
# ─────────────────────────────────────────────────────────────
DEFAULT_SETTINGS: dict = {
    # Общие
    "company_name": "Astrix CRM",
    "company_email": "info@astrix-crm.local",
    "timezone": "UTC",
    "locale": "ru",
    
    # Валюта и форматы
    "default_currency": "USD",
    "date_format": "YYYY-MM-DD",
    "time_format": "24h",
    
    # CRM-настройки
    "default_funnel_name": "Основная воронка",
    "default_lead_source": "website",
    "max_leads_per_user": 1000,
    "max_deals_per_user": 500,
    
    # Уведомления
    "email_notifications_enabled": False,
    "smtp_host": "",
    "smtp_port": 587,
    "smtp_user": "",
    "smtp_password": "",
    "smtp_use_tls": True,
    
    # Интерфейс
    "theme": "light",
    "items_per_page": 25,
    
    # Безопасность
    "session_timeout_minutes": 30,
    "require_2fa": False,
    
    # Rust-модуль
    "rust_validation_enabled": True,
    "redis_cache_enabled": True,
    
    # ─── API-ключи внешних сервисов ────────────────────────
    "api_keys": {
        "telegram_bot_token": "",
        "openai_api_key": "",
        "stripe_secret_key": "",
        "google_maps_api_key": "",
        "custom_webhook_url": "",
    }
}


# ─────────────────────────────────────────────────────────────
# Схема API-ключей
# ─────────────────────────────────────────────────────────────
class ApiKeysData(BaseModel):
    """API-ключи внешних сервисов."""
    telegram_bot_token: str = Field(default="", description="Telegram Bot Token")
    openai_api_key: str = Field(default="", description="OpenAI API Key")
    stripe_secret_key: str = Field(default="", description="Stripe Secret Key")
    google_maps_api_key: str = Field(default="", description="Google Maps API Key")
    custom_webhook_url: str = Field(default="", description="Custom Webhook URL")


# ─────────────────────────────────────────────────────────────
# Полная схема настроек
# ─────────────────────────────────────────────────────────────
class SystemSettingsData(BaseModel):
    """Полная схема настроек с валидацией."""
    
    # Общие
    company_name: str = Field(default="Astrix CRM", min_length=1, max_length=100)
    company_email: EmailStr = Field(default="info@astrix-crm.local")
    timezone: str = Field(default="UTC", max_length=50)
    locale: Literal["ru", "en", "es", "de", "fr"] = Field(default="ru")
    
    # Валюта и форматы
    default_currency: Literal["USD", "EUR", "RUB", "GBP", "CNY"] = Field(default="USD")
    date_format: Literal["YYYY-MM-DD", "DD.MM.YYYY", "MM/DD/YYYY"] = Field(default="YYYY-MM-DD")
    time_format: Literal["24h", "12h"] = Field(default="24h")
    
    # CRM
    default_funnel_name: str = Field(default="Основная воронка")
    default_lead_source: str = Field(default="website")
    max_leads_per_user: int = Field(default=1000, ge=1, le=100000)
    max_deals_per_user: int = Field(default=500, ge=1, le=100000)
    
    # Уведомления
    email_notifications_enabled: bool = Field(default=False)
    smtp_host: str = Field(default="")
    smtp_port: int = Field(default=587, ge=1, le=65535)
    smtp_user: str = Field(default="")
    smtp_password: str = Field(default="")
    smtp_use_tls: bool = Field(default=True)
    
    # Интерфейс
    theme: Literal["light", "dark", "auto"] = Field(default="light")
    items_per_page: int = Field(default=25, ge=10, le=100)
    
    # Безопасность
    session_timeout_minutes: int = Field(default=30, ge=5, le=1440)
    require_2fa: bool = Field(default=False)
    
    # Rust/Redis
    rust_validation_enabled: bool = Field(default=True)
    redis_cache_enabled: bool = Field(default=True)
    
    # API-ключи
    api_keys: ApiKeysData = Field(default_factory=ApiKeysData)


# ─────────────────────────────────────────────────────────────
# Схема для ответа API
# ─────────────────────────────────────────────────────────────
class SystemSettingsResponse(BaseModel):
    """Ответ API с метаданными."""
    model_config = ConfigDict(from_attributes=True)
    
    id: uuid.UUID
    schema_version: int
    settings: SystemSettingsData
    last_modified_by: str | None = None
    updated_at: datetime


# ─────────────────────────────────────────────────────────────
# Схема для частичного обновления
# ─────────────────────────────────────────────────────────────
class SystemSettingsUpdate(BaseModel):
    """Частичное обновление настроек (только изменённые поля)."""
    settings: dict = Field(..., description="Словарь с изменяемыми настройками")


# ─────────────────────────────────────────────────────────────
# Схема для Factory Reset
# ─────────────────────────────────────────────────────────────
class FactoryResetRequest(BaseModel):
    """Запрос на сброс настроек до заводских."""
    confirm: bool = Field(..., description="Подтверждение сброса (должно быть True)")
    confirm_text: str = Field(
        ...,
        description="Напишите 'RESET' для подтверждения",
        pattern=r"^RESET$"
    )
