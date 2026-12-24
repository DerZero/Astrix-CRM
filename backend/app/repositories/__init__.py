# ═══════════════════════════════════════════════════════════════
# Astrix-CRM — реэкспорт репозиториев
# backend/app/repositories/__init__.py
# ═══════════════════════════════════════════════════════════════

from app.repositories.base import BaseRepository
from app.repositories.user import UserRepository
from app.repositories.lead import LeadRepository
from app.repositories.deal import DealRepository
from app.repositories.funnel import FunnelRepository, StageRepository

__all__ = [
    "BaseRepository",
    "UserRepository",
    "LeadRepository",
    "DealRepository",
    "FunnelRepository",
    "StageRepository",
]
