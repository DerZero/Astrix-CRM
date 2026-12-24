# ═══════════════════════════════════════════════════════════════
# Astrix-CRM — схемы Lead (с Rust-валидацией)
# backend/app/schemas/lead.py
# ═══════════════════════════════════════════════════════════════

import uuid
from pydantic import Field, field_validator, ValidationError
import astrix_rust  # Импортируем наш Rust-модуль

from app.schemas.base import BaseSchema
from app.models.lead import LeadStatus

class LeadCreate(BaseSchema):
    owner_id: uuid.UUID | None = None
    company_id: uuid.UUID | None = None
    contact_id: uuid.UUID | None = None
    source: str | None = None
    notes: str | None = None

    # Поля, которые будут проверяться через Rust
    email: str = Field(..., description="Email лида")
    phone: str | None = Field(None, description="Телефон лида")

    @field_validator('email')
    @classmethod
    def validate_email_via_rust(cls, v: str) -> str:
        """Используем Rust для сверхбыстрой валидации email."""
        if not astrix_rust.validate_email(v):
            raise ValueError("Неверный формат email (проверено через Rust)")
        return v.lower()

    @field_validator('phone')
    @classmethod
    def validate_phone_via_rust(cls, v: str | None) -> str | None:
        """Используем Rust для валидации телефона, если он предоставлен."""
        if v is not None and not astrix_rust.validate_phone(v):
            raise ValueError("Неверный формат телефона (проверено через Rust)")
        return v

class LeadResponse(BaseSchema):
    id: uuid.UUID
    owner_id: uuid.UUID | None = None
    company_id: uuid.UUID | None = None
    contact_id: uuid.UUID | None = None
    source: str | None = None
    status: LeadStatus
    notes: str | None = None
    is_deleted: bool