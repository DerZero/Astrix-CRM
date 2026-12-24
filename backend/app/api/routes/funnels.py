# ═══════════════════════════════════════════════════════════════
# Astrix-CRM — роуты воронок (с Rust-аналитикой)
# backend/app/api/routes/funnels.py
# ═══════════════════════════════════════════════════════════════

import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.schemas.funnel import FunnelCreate, FunnelResponse, StageCreate, StageResponse
from app.services.funnel_service import FunnelService

router = APIRouter(prefix="/funnels", tags=["Funnels"])


@router.post(
    "/",
    response_model=FunnelResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создать воронку"
)
async def create_funnel(
    funnel_in: FunnelCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Создать новую воронку продаж."""
    funnel_service = FunnelService(db)
    funnel = await funnel_service.create_funnel(funnel_in)
    return funnel


@router.post(
    "/{funnel_id}/stages",
    response_model=StageResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Добавить этап в воронку"
)
async def add_stage(
    funnel_id: uuid.UUID,
    stage_in: StageCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Добавить новый этап в воронку."""
    funnel_service = FunnelService(db)
    stage = await funnel_service.add_stage(funnel_id, stage_in)
    return stage


@router.get(
    "/{funnel_id}",
    response_model=FunnelResponse,
    summary="Получить воронку с этапами"
)
async def get_funnel(
    funnel_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Получить воронку с загруженными этапами."""
    funnel_service = FunnelService(db)
    funnel = await funnel_service.get_funnel_with_stages(funnel_id)
    
    if not funnel:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Воронка не найдена",
        )
    
    return funnel


@router.get(
    "/{funnel_id}/metrics",
    summary="Рассчитать метрики воронки (Rust-аналитика)"
)
async def get_funnel_metrics(
    funnel_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Рассчитать метрики воронки через Rust.
    
    Возвращает:
    - **win_rate**: процент выигранных сделок
    - **avg_deal**: средняя сумма выигранной сделки
    - **total_amount**: общая сумма всех сделок
    - **conversion_rate**: конверсия воронки
    """
    funnel_service = FunnelService(db)
    metrics = await funnel_service.compute_metrics(funnel_id)
    return metrics


@router.get(
    "/{funnel_id}/kanban",
    summary="Получить данные для Kanban-доски (Rust-сортировка)"
)
async def get_kanban_data(
    funnel_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Получить данные для Kanban-доски.
    
    Сделки сгруппированы по этапам и отсортированы через Rust.
    """
    funnel_service = FunnelService(db)
    kanban_data = await funnel_service.sort_deals_for_kanban(funnel_id)
    return kanban_data
