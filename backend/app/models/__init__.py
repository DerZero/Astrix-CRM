# ═══════════════════════════════════════════════════════════════
# Astrix-CRM — реэкспорт моделей
# backend/app/models/__init__.py
# ═══════════════════════════════════════════════════════════════

from app.models.base import Base, TimestampMixin, SoftDeleteMixin
from app.models.user import User
from app.models.company import Company
from app.models.contact import Contact
from app.models.funnel import Funnel
from app.models.stage import Stage
from app.models.lead import Lead, LeadStatus
from app.models.deal import Deal, DealStatus
from app.models.settings import SystemSettings  # ← ДОБАВЬ

__all__ = [
    "Base", "TimestampMixin", "SoftDeleteMixin",
    "User", "Company", "Contact", "Funnel", "Stage",
    "Lead", "LeadStatus", "Deal", "DealStatus",
    "SystemSettings",  # ← ДОБАВЬ
]