# ═══════════════════════════════════════════════════════════════
# Astrix-CRM — роуты пользователей
# backend/app/api/routes/users.py
# ═══════════════════════════════════════════════════════════════

import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.schemas.user import UserResponse
from app.services.user_service import UserService

router = APIRouter(prefix="/users", tags=["Users"])


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Получить текущего пользователя"
)
async def get_current_user_profile(current_user: User = Depends(get_current_user)):
    """
    Получить информацию о текущем аутентифицированном пользователе.
    
    Требует JWT-токен в заголовке `Authorization: Bearer <token>`.
    """
    return current_user


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    summary="Получить пользователя по ID"
)
async def get_user(
    user_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Получить пользователя по UUID."""
    user_service = UserService(db)
    user = await user_service.get_by_id(user_id)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден",
        )
    
    return user
