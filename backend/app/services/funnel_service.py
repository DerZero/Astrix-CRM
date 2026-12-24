# ═══════════════════════════════════════════════════════════════
# Astrix-CRM — сервис Funnel (с Rust-аналитикой)
# backend/app/services/funnel_service.py
# ═══════════════════════════════════════════════════════════════

import uuid
from sqlalchemy.ext.asyncio import AsyncSession
import astrix_rust

from app.repositories.funnel import FunnelRepository, StageRepository
from app.repositories.deal import DealRepository
from app.schemas.funnel import FunnelCreate, StageCreate


class FunnelService:
    def __init__(self, session: AsyncSession):
        self.funnel_repo = FunnelRepository(session)
        self.stage_repo = StageRepository(session)
        self.deal_repo = DealRepository(session)

    async def create_funnel(self, funnel_in: FunnelCreate):
        """Создать воронку."""
        funnel_data = funnel_in.model_dump()
        return await self.funnel_repo.create(funnel_data)

    async def add_stage(self, funnel_id: uuid.UUID, stage_in: StageCreate):
        """Добавить этап в воронку."""
        stage_data = stage_in.model_dump()
        stage_data["funnel_id"] = funnel_id
        return await self.stage_repo.create(stage_data)

    async def get_funnel_with_stages(self, funnel_id: uuid.UUID):
        """Получить воронку с этапами."""
        return await self.funnel_repo.get_with_stages(funnel_id)

    async def compute_metrics(self, funnel_id: uuid.UUID) -> dict:
        """
        Рассчитать метрики воронки через Rust.
        
        Returns:
            {
                "win_rate": float,
                "avg_deal": float,
                "total_amount": float,
                "total_won": int,
                "total_lost": int,
                "total_open": int,
                "total_closed": int,
                "conversion_rate": float
            }
        """
        # 1. Получаем все этапы воронки
        stages = await self.stage_repo.get_by_funnel(funnel_id)
        if not stages:
            return {"error": "Воронка не найдена или не имеет этапов"}
        
        stage_ids = [stage.id for stage in stages]
        
        # 2. Получаем все сделки в этих этапах
        all_deals = []
        for stage_id in stage_ids:
            deals = await self.deal_repo.get_by_stage(stage_id, limit=10000)
            all_deals.extend(deals)
        
        if not all_deals:
            return {
                "win_rate": 0.0,
                "avg_deal": 0.0,
                "total_amount": 0.0,
                "total_won": 0,
                "total_lost": 0,
                "total_open": 0,
                "total_closed": 0,
                "conversion_rate": 0.0,
            }
        
        # 3. Готовим данные для Rust
        deals_for_rust = [
            {
                "amount": float(deal.amount),
                "status": deal.status.value,  # "won", "lost", "open"
            }
            for deal in all_deals
        ]
        
        # 4. Вызываем Rust для расчёта метрик (молниеносно!)
        metrics = astrix_rust.compute_funnel_metrics(deals_for_rust)
        
        # 5. Рассчитываем конверсию (всего сделок / всего лидов)
        total_deals = len(all_deals)
        total_closed = metrics["total_closed"]
        conversion_rate = astrix_rust.calculate_conversion(total_deals, total_closed)
        
        metrics["conversion_rate"] = conversion_rate
        
        return metrics

    async def sort_deals_for_kanban(self, funnel_id: uuid.UUID) -> dict:
        """
        Подготовить данные для Kanban-доски.
        Сделки сгруппированы по этапам и отсортированы.
        
        Returns:
            {
                "stages": [
                    {
                        "id": uuid,
                        "name": str,
                        "deals": [Deal, Deal, ...]
                    },
                    ...
                ]
            }
        """
        # 1. Получаем воронку с этапами
        funnel = await self.funnel_repo.get_with_stages(funnel_id)
        if not funnel:
            return {"error": "Воронка не найдена"}
        
        # 2. Для каждого этапа получаем сделки
        kanban_data = []
        for stage in funnel.stages:
            deals = await self.deal_repo.get_by_stage(stage.id, limit=1000)
            
            # 3. Сортируем сделки через Rust (по порядку этапов)
            stage_names = [s.name for s in funnel.stages]
            deals_for_sort = [
                {"id": str(deal.id), "stage": stage.name, "amount": float(deal.amount)}
                for deal in deals
            ]
            
            # Rust сортирует сделки по порядку этапов
            sorted_deals = astrix_rust.sort_deals_by_stage(deals_for_sort, stage_names)
            
            kanban_data.append({
                "id": str(stage.id),
                "name": stage.name,
                "order_index": stage.order_index,
                "probability": stage.probability,
                "deals": deals,  # Возвращаем оригинальные объекты Deal
            })
        
        return {"stages": kanban_data}
