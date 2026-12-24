# ═══════════════════════════════════════════════════════════════
# Astrix-CRM — роуты сделок
# backend/app/api/routes/deals.py
# ═══════════════════════════════════════════════════════════════

import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.schemas.deal import DealCreate, DealResponse
from app.services.deal_service import DealService

router = APIRouter(prefix="/deals", tags=["Deals"])


@router.post(
    "/",
    response_model=DealResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создать сделку"
)
async def create_deal(
    deal_in: DealCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Создать новую сделку.
    
    - **amount**: валидируется через Rust (должна быть > 0)
    - **stage_id**: UUID этапа воронки
    """
    deal_service = DealService(db)
    deal = await deal_service.create(deal_in)
    return deal


@router.get(
    "/",
    response_model=list[DealResponse],
    summary="Получить список сделок"
)
async def get_deals(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Получить список сделок с пагинацией."""
    deal_service = DealService(db)
    from app.repositories.deal import DealRepository
    repo = DealRepository(db)
    deals = await repo.get_many(skip=skip, limit=limit)
    return deals


@router.get(
    "/{deal_id}",
    response_model=DealResponse,
    summary="Получить сделку по ID"
)
async def get_deal(
    deal_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Получить сделку по UUID."""
    deal_service = DealService(db)
    deal = await deal_service.get_by_id(deal_id)
    
    if not deal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Сделка не найдена",
        )
    
    return deal


@router.patch(
    "/{deal_id}/move/{stage_id}",
    response_model=DealResponse,
    summary="Переместить сделку на другой этап"
)
async def move_deal_to_stage(
    deal_id: uuid.UUID,
    stage_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Переместить сделку на другой этап воронки (для Kanban-доски)."""
    deal_service = DealService(db)
    deal = await deal_service.move_to_stage(deal_id, stage_id)
    
    if not deal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Сделка не найдена",
        )
    
    return deal


@router.patch(
    "/{deal_id}/won",
    response_model=DealResponse,
    summary="Пометить сделку как выигранную"
)
async def mark_deal_as_won(
    deal_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Пометить сделку как выигранную (status='won')."""
    deal_service = DealService(db)
    deal = await deal_service.mark_as_won(deal_id)
    
    if not deal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Сделка не найдена",
        )
    
    return deal


@router.patch(
    "/{deal_id}/lost",
    response_model=DealResponse,
    summary="Пометить сделку как проигранную"
)
async def mark_deal_as_lost(
    deal_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Пометить сделку как проигранную (status='lost')."""
    deal_service = DealService(db)
    deal = await deal_service.mark_as_lost(deal_id)
    
    if not deal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Сделка не найдена",
        )
    
    return deal
