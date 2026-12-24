# ═══════════════════════════════════════════════════════════════
# Astrix-CRM — схемы Funnel и Stage
# backend/app/schemas/funnel.py
# ═══════════════════════════════════════════════════════════════

import uuid
from pydantic import Field

from app.schemas.base import BaseSchema

class StageCreate(BaseSchema):
    name: str = Field(..., min_length=2)
    order_index: int = Field(..., ge=0)
    probability: int = Field(default=0, ge=0, le=100)

class StageResponse(BaseSchema):
    id: uuid.UUID
    funnel_id: uuid.UUID
    name: str
    order_index: int
    probability: int
    is_deleted: bool

class FunnelCreate(BaseSchema):
    name: str = Field(..., min_length=2)
    description: str | None = None

class FunnelResponse(BaseSchema):
    id: uuid.UUID
    name: str
    description: str | None = None
    is_deleted: bool
    # stages: list[StageResponse]  # Можно добавить позже для вложенных ответов