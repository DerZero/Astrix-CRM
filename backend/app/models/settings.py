# ═══════════════════════════════════════════════════════════════
# Astrix-CRM — модель системных настроек
# backend/app/models/settings.py
# ═══════════════════════════════════════════════════════════════

import uuid
from sqlalchemy import String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin


class SystemSettings(Base, TimestampMixin):
    """
    Singleton-модель системных настроек CRM.
    
    В БД хранится ОДНА строка с JSONB-полем `settings`.
    Доступ через SystemSettingsService (с кэшированием в Redis).
    """
    __tablename__ = "system_settings"

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4
    )
    # Версия схемы настроек — для будущих миграций формата
    schema_version: Mapped[int] = mapped_column(default=1, nullable=False)
    # Все настройки хранятся как JSONB
    settings: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    # Кто последний менял настройки
    last_modified_by: Mapped[str] = mapped_column(String(255), nullable=True)
