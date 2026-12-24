# ═══════════════════════════════════════════════════════════════
# Astrix-CRM — реэкспорт сервисов
# backend/app/services/__init__.py
# ═══════════════════════════════════════════════════════════════

from app.services.user_service import UserService
from app.services.lead_service import LeadService
from app.services.deal_service import DealService
from app.services.funnel_service import FunnelService
from app.services.settings_service import SystemSettingsService

__all__ = [
    "UserService",
    "LeadService",
    "DealService",
    "FunnelService",
    "SystemSettingsService",
]