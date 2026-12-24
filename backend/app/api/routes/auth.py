# ═══════════════════════════════════════════════════════════════
# Astrix-CRM — роуты аутентификации
# backend/app/api/routes/auth.py
# ═══════════════════════════════════════════════════════════════

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import decode_token, create_token_pair
from app.schemas.user import UserCreate, UserResponse
from app.services.user_service import UserService

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Регистрация нового пользователя"
)
async def register(user_in: UserCreate, db: AsyncSession = Depends(get_db)):
    """
    Регистрация нового пользователя.
    
    - **email**: уникальный email
    - **password**: минимум 8 символов
    - **full_name**: опционально
    """
    user_service = UserService(db)
    try:
        user = await user_service.register(user_in)
        return user
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.post(
    "/login",
    summary="Получить JWT-токены (access + refresh)"
)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db),
):
    """
    Аутентификация пользователя и выдача JWT-токенов.
    
    - **username**: email пользователя
    - **password**: пароль
    
    Возвращает:
    ```json
    {
        "access_token": "...",
        "refresh_token": "...",
        "token_type": "bearer"
    }
    ```
    """
    user_service = UserService(db)
    tokens = await user_service.authenticate(form_data.username, form_data.password)
    
    if not tokens:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный email или пароль",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return tokens


@router.post(
    "/refresh",
    summary="Обновить access-токен через refresh-токен"
)
async def refresh_token(refresh_token: str):
    """
    Обновление access-токена через refresh-токен.
    
    - **refresh_token**: JWT refresh-токен
    
    Возвращает новую пару токенов.
    """
    payload = decode_token(refresh_token)
    
    if payload is None or payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Невалидный refresh-токен",
        )
    
    user_id = payload.get("sub")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Невалидный refresh-токен",
        )
    
    # Генерируем новую пару токенов
    new_tokens = create_token_pair({"sub": user_id})
    return new_tokens
