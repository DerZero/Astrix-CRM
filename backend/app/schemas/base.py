# ═══════════════════════════════════════════════════════════════
# Astrix-CRM — базовые Pydantic-схемы
# backend/app/schemas/base.py
# ═══════════════════════════════════════════════════════════════

from pydantic import BaseModel, ConfigDict

class BaseSchema(BaseModel):
    """Базовая схема с настройками для работы с SQLAlchemy-моделями."""
    model_config = ConfigDict(from_attributes=True)