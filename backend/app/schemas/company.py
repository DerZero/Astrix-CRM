# ═══════════════════════════════════════════════════════════════
# Astrix-CRM — схемы Company
# backend/app/schemas/company.py
# ═══════════════════════════════════════════════════════════════

import uuid
from pydantic import HttpUrl

from app.schemas.base import BaseSchema

class CompanyCreate(BaseSchema):
    name: str
    industry: str | None = None
    website: HttpUrl | None = None

class CompanyResponse(BaseSchema):
    id: uuid.UUID
    name: str
    industry: str | None = None
    website: str | None = None
    is_deleted: bool