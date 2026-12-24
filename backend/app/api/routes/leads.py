# ═══════════════════════════════════════════════════════════════
# Astrix-CRM — роуты лидов (с Rust-пакетной валидацией)
# backend/app/api/routes/leads.py
# ═══════════════════════════════════════════════════════════════

import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.schemas.lead import LeadCreate, LeadResponse
from app.services.lead_service import LeadService

router = APIRouter(prefix="/leads", tags=["Leads"])


@router.post(
    "/",
    response_model=LeadResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создать лида"
)
async def create_lead(
    lead_in: LeadCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Создать нового лида.
    
    - **email**: валидируется через Rust
    - **phone**: опционально, валидируется через Rust
    """
    lead_service = LeadService(db)
    lead = await lead_service.create(lead_in)
    return lead


@router.post(
    "/batch",
    summary="Пакетное создание лидов (Rust-валидация)"
)
async def batch_create_leads(
    leads_data: list[dict],
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Пакетное создание лидов с молниеносной Rust-валидацией.
    
    Принимает список словарей с данными лидов.
    Возвращает статистику валидации и список созданных лидов.
    
    Пример запроса:
    ```json
    [
        {"email": "user1@example.com", "phone": "+79991234567"},
        {"email": "bad-email", "phone": "123"},
        {"email": "user2@example.com", "phone": "+14155552671"}
    ]
    ```
    """
    lead_service = LeadService(db)
    result = await lead_service.batch_create(leads_data)
    
    return {
        "valid_count": result["valid_count"],
        "invalid_count": result["invalid_count"],
        "created_leads": [
            LeadResponse.model_validate(lead).model_dump()
            for lead in result["created_leads"]
        ],
        "validation_results": result["validation_results"],
    }


@router.get(
    "/",
    response_model=list[LeadResponse],
    summary="Получить список лидов"
)
async def get_leads(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Получить список лидов с пагинацией."""
    lead_service = LeadService(db)
    leads = await lead_service.get_all(skip=skip, limit=limit)
    return leads


@router.get(
    "/{lead_id}",
    response_model=LeadResponse,
    summary="Получить лида по ID"
)
async def get_lead(
    lead_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Получить лида по UUID."""
    lead_service = LeadService(db)
    lead = await lead_service.get_by_id(lead_id)
    
    if not lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Лид не найден",
        )
    
    return lead
