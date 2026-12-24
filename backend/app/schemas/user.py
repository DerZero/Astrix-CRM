# ═══════════════════════════════════════════════════════════════
# Astrix-CRM — схемы User
# backend/app/schemas/user.py
# ═══════════════════════════════════════════════════════════════

import uuid
from pydantic import EmailStr, Field

from app.schemas.base import BaseSchema

class UserCreate(BaseSchema):
    email: EmailStr
    password: str = Field(..., min_length=8, description="Минимум 8 символов")
    full_name: str | None = None

class UserResponse(BaseSchema):
    id: uuid.UUID
    email: str
    full_name: str | None = None
    is_active: bool
    is_superuser: bool
    # hashed_password намеренно исключён из ответа