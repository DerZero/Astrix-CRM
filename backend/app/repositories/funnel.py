# ═══════════════════════════════════════════════════════════════
# Astrix-CRM — репозиторий Funnel и Stage
# backend/app/repositories/funnel.py
# ═══════════════════════════════════════════════════════════════

import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.funnel import Funnel
from app.models.stage import Stage
from app.repositories.base import BaseRepository


class FunnelRepository(BaseRepository[Funnel]):
    model = Funnel

    async def get_with_stages(self, id: uuid.UUID) -> Funnel | None:
        """Получить воронку с загруженными этапами (eager loading)."""
        stmt = (
            select(Funnel)
            .options(selectinload(Funnel.stages))
            .where(Funnel.id == id, Funnel.is_deleted == False)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()


class StageRepository(BaseRepository[Stage]):
    model = Stage

    async def get_by_funnel(self, funnel_id: uuid.UUID) -> list[Stage]:
        """Получить все этапы воронки (отсортированы по order_index)."""
        return await self.get_many(funnel_id=funnel_id, limit=1000)
