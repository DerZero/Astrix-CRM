# ═══════════════════════════════════════════════════════════════
# Astrix-CRM — схемы Contact
# backend/app/schemas/contact.py
# ═══════════════════════════════════════════════════════════════

import uuid
from pydantic import EmailStr, Field

from app.schemas.base import BaseSchema

class ContactCreate(BaseSchema):
    company_id: uuid.UUID | None = None
    first_name: str = Field(..., min_length=1)
    last_name: str = Field(..., min_length=1)
    email: EmailStr | None = None
    phone: str | None = None

class ContactResponse(BaseSchema):
    id: uuid.UUID
    company_id: uuid.UUID | None = None
    first_name: str
    last_name: str
    email: str | None = None
    phone: str | None = None
    is_deleted: bool