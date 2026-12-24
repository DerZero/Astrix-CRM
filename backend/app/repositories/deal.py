# ═══════════════════════════════════════════════════════════════
# Astrix-CRM — репозиторий Deal
# backend/app/repositories/deal.py
# ═══════════════════════════════════════════════════════════════

import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.deal import Deal, DealStatus
from app.repositories.base import BaseRepository


class DealRepository(BaseRepository[Deal]):
    model = Deal

    async def get_by_stage(self, stage_id: uuid.UUID, limit: int = 100) -> list[Deal]:
        """Получить сделки по этапу воронки."""
        return await self.get_many(stage_id=stage_id, limit=limit)

    async def get_by_status(self, status: DealStatus, limit: int = 100) -> list[Deal]:
        """Получить сделки по статусу."""
        return await self.get_many(status=status, limit=limit)

    async def get_by_owner(self, owner_id: uuid.UUID, limit: int = 100) -> list[Deal]:
        """Получить сделки по владельцу."""
        return await self.get_many(owner_id=owner_id, limit=limit)
