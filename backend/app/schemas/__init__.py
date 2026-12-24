# ═══════════════════════════════════════════════════════════════
# Astrix-CRM — реэкспорт схем
# backend/app/schemas/__init__.py
# ═══════════════════════════════════════════════════════════════

from app.schemas.base import BaseSchema
from app.schemas.user import UserCreate, UserResponse
from app.schemas.company import CompanyCreate, CompanyResponse
from app.schemas.contact import ContactCreate, ContactResponse
from app.schemas.lead import LeadCreate, LeadResponse
from app.schemas.deal import DealCreate, DealResponse
from app.schemas.funnel import FunnelCreate, FunnelResponse, StageCreate, StageResponse
from app.schemas.settings import (
    SystemSettingsData,
    SystemSettingsResponse,
    SystemSettingsUpdate,
    FactoryResetRequest,
    ApiKeysData,
    DEFAULT_SETTINGS,
)

__all__ = [
    "BaseSchema",
    "UserCreate", "UserResponse",
    "CompanyCreate", "CompanyResponse",
    "ContactCreate", "ContactResponse",
    "LeadCreate", "LeadResponse",
    "DealCreate", "DealResponse",
    "FunnelCreate", "FunnelResponse",
    "StageCreate", "StageResponse",
    "SystemSettingsData", "SystemSettingsResponse",
    "SystemSettingsUpdate", "FactoryResetRequest",
    "ApiKeysData", "DEFAULT_SETTINGS",
]