# ═══════════════════════════════════════════════════════════════
# Astrix-CRM — сервис Lead (с Rust-пакетной валидацией)
# backend/app/services/lead_service.py
# ═══════════════════════════════════════════════════════════════

import uuid
from sqlalchemy.ext.asyncio import AsyncSession
import astrix_rust

from app.repositories.lead import LeadRepository
from app.schemas.lead import LeadCreate


class LeadService:
    def __init__(self, session: AsyncSession):
        self.repo = LeadRepository(session)

    async def create(self, lead_in: LeadCreate):
        """Создать одного лида (валидация уже прошла в Pydantic)."""
        lead_data = lead_in.model_dump()
        return await self.repo.create(lead_data)

    async def batch_create(self, leads_data: list[dict]) -> dict:
        """
        Пакетное создание лидов с Rust-валидацией.
        
        Args:
            leads_data: Список словарей с данными лидов
        
        Returns:
            {
                "valid_count": int,
                "invalid_count": int,
                "created_leads": list[Lead],
                "validation_results": list[dict]
            }
        """
        # 1. Пакетная валидация через Rust (молниеносно!)
        validation_results = astrix_rust.batch_validate_leads(leads_data)
        
        valid_count = sum(1 for r in validation_results if r["valid"])
        invalid_count = len(validation_results) - valid_count
        
        # 2. Создаём только валидные лиды
        created_leads = []
        for lead_data, validation in zip(leads_data, validation_results):
            if validation["valid"]:
                lead = await self.repo.create(lead_data)
                created_leads.append(lead)
        
        return {
            "valid_count": valid_count,
            "invalid_count": invalid_count,
            "created_leads": created_leads,
            "validation_results": validation_results,
        }

    async def get_by_id(self, id: uuid.UUID):
        """Получить лида по ID."""
        return await self.repo.get(id)

    async def get_all(self, skip: int = 0, limit: int = 100):
        """Получить всех лидов с пагинацией."""
        return await self.repo.get_many(skip=skip, limit=limit)
