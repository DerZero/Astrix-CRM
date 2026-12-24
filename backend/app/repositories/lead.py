# ═══════════════════════════════════════════════════════════════
# Astrix-CRM — репозиторий Lead
# backend/app/repositories/lead.py
# ═══════════════════════════════════════════════════════════════

import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.lead import Lead, LeadStatus
from app.repositories.base import BaseRepository


class LeadRepository(BaseRepository[Lead]):
    model = Lead

    async def get_by_status(self, status: LeadStatus, limit: int = 100) -> list[Lead]:
        """Получить лиды по статусу."""
        return await self.get_many(status=status, limit=limit)

    async def get_by_owner(self, owner_id: uuid.UUID, limit: int = 100) -> list[Lead]:
        """Получить лиды по владельцу."""
        return await self.get_many(owner_id=owner_id, limit=limit)
