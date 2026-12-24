# ═══════════════════════════════════════════════════════════════
# Astrix-CRM — схемы Deal (с Rust-валидацией)
# backend/app/schemas/deal.py
# ═══════════════════════════════════════════════════════════════

import uuid
from datetime import date
from pydantic import Field, field_validator
import astrix_rust

from app.schemas.base import BaseSchema
from app.models.deal import DealStatus

class DealCreate(BaseSchema):
    owner_id: uuid.UUID | None = None
    lead_id: uuid.UUID | None = None
    contact_id: uuid.UUID | None = None
    stage_id: uuid.UUID
    
    title: str = Field(..., min_length=3, max_length=255)
    amount: float = Field(..., gt=0, description="Сумма сделки должна быть > 0")
    currency: str = Field(default="USD", min_length=3, max_length=3)
    expected_close_date: date | None = None

    @field_validator('amount')
    @classmethod
    def validate_amount_via_rust(cls, v: float) -> float:
        """Двойная проверка: Pydantic (gt=0) + Rust (is_finite и > 0)."""
        if not astrix_rust.validate_deal_amount(v):
            raise ValueError("Некорректная сумма сделки (проверено через Rust)")
        return v

class DealResponse(BaseSchema):
    id: uuid.UUID
    owner_id: uuid.UUID | None = None
    lead_id: uuid.UUID | None = None
    contact_id: uuid.UUID | None = None
    stage_id: uuid.UUID
    title: str
    amount: float
    currency: str
    expected_close_date: date | None = None
    status: DealStatus
    is_deleted: bool