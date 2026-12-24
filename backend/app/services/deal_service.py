# ═══════════════════════════════════════════════════════════════
# Astrix-CRM — сервис Deal
# backend/app/services/deal_service.py
# ═══════════════════════════════════════════════════════════════

import uuid
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.deal import DealRepository
from app.schemas.deal import DealCreate


class DealService:
    def __init__(self, session: AsyncSession):
        self.repo = DealRepository(session)

    async def create(self, deal_in: DealCreate):
        """Создать сделку (валидация суммы уже прошла в Pydantic + Rust)."""
        deal_data = deal_in.model_dump()
        return await self.repo.create(deal_data)

    async def get_by_id(self, id: uuid.UUID):
        """Получить сделку по ID."""
        return await self.repo.get(id)

    async def get_by_stage(self, stage_id: uuid.UUID, limit: int = 100):
        """Получить сделки по этапу воронки (для Kanban-доски)."""
        return await self.repo.get_by_stage(stage_id, limit)

    async def move_to_stage(self, deal_id: uuid.UUID, new_stage_id: uuid.UUID):
        """Переместить сделку на другой этап воронки."""
        return await self.repo.update(deal_id, {"stage_id": new_stage_id})

    async def mark_as_won(self, deal_id: uuid.UUID):
        """Пометить сделку как выигранную."""
        return await self.repo.update(deal_id, {"status": "won"})

    async def mark_as_lost(self, deal_id: uuid.UUID):
        """Пометить сделку как проигранную."""
        return await self.repo.update(deal_id, {"status": "lost"})
