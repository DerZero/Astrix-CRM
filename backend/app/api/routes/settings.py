# ═══════════════════════════════════════════════════════════════
# Astrix-CRM — роуты системных настроек
# backend/app/api/routes/settings.py
# ═══════════════════════════════════════════════════════════════

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from redis.asyncio import Redis

from app.core.database import get_db, get_redis
from app.api.deps import get_current_user
from app.models.user import User
from app.schemas.settings import (
    SystemSettingsResponse,
    SystemSettingsUpdate,
    SystemSettingsData,
    FactoryResetRequest,
    DEFAULT_SETTINGS,
)
from app.services.settings_service import SystemSettingsService

router = APIRouter(prefix="/settings", tags=["Settings"])


def _check_superuser(user: User) -> None:
    """Проверка, что пользователь — суперюзер."""
    if not user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Только администратор может изменять системные настройки",
        )


@router.get(
    "/",
    response_model=SystemSettingsResponse,
    summary="Получить текущие настройки системы"
)
async def get_settings(
    db: AsyncSession = Depends(get_db),
    redis: Redis = Depends(get_redis),
    current_user: User = Depends(get_current_user),
):
    """
    Получить все системные настройки.
    
    Поддерживает кэширование в Redis (TTL 5 мин).
    Доступно любому аутентифицированному пользователю.
    """
    service = SystemSettingsService(db, redis)
    return await service.get_settings()


@router.get(
    "/defaults",
    summary="Получить заводские настройки (без применения)"
)
async def get_default_settings(
    current_user: User = Depends(get_current_user),
):
    """
    Получить заводские настройки (для превью перед сбросом).
    
    Не изменяет текущие настройки.
    """
    return {
        "defaults": DEFAULT_SETTINGS,
        "description": "Заводские настройки. Не применены к системе."
    }


@router.put(
    "/",
    response_model=SystemSettingsResponse,
    summary="Обновить настройки (частичное обновление)"
)
async def update_settings(
    update: SystemSettingsUpdate,
    db: AsyncSession = Depends(get_db),
    redis: Redis = Depends(get_redis),
    current_user: User = Depends(get_current_user),
):
    """
    Частичное обновление настроек.
    
    Требует прав суперюзера.
    Принимает только изменяемые поля, остальные остаются нетронутыми.
    
    Пример:
    ```json
    {
        "settings": {
            "company_name": "Новое имя",
            "timezone": "Europe/Moscow",
            "api_keys": {
                "telegram_bot_token": "123456:ABC..."
            }
        }
    }
    ```
    """
    _check_superuser(current_user)
    
    service = SystemSettingsService(db, redis)
    try:
        return await service.update_settings(
            update.settings,
            modified_by=current_user.email
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.put(
    "/{key}",
    response_model=SystemSettingsResponse,
    summary="Обновить одну настройку"
)
async def update_single_setting(
    key: str,
    value: dict,
    db: AsyncSession = Depends(get_db),
    redis: Redis = Depends(get_redis),
    current_user: User = Depends(get_current_user),
):
    """
    Обновить одну настройку по ключу.
    
    Пример: PUT /settings/theme
    ```json
    {"value": "dark"}
    ```
    """
    _check_superuser(current_user)
    
    if "value" not in value:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Поле 'value' обязательно",
        )
    
    service = SystemSettingsService(db, redis)
    try:
        return await service.set_single(
            key,
            value["value"],
            modified_by=current_user.email
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.post(
    "/reset",
    response_model=SystemSettingsResponse,
    summary="🔥 Сброс настроек до заводских (Factory Reset)"
)
async def factory_reset(
    request: FactoryResetRequest,
    db: AsyncSession = Depends(get_db),
    redis: Redis = Depends(get_redis),
    current_user: User = Depends(get_current_user),
):
    """
    🔥 СБРОС ВСЕХ НАСТРОЕК ДО ЗАВОДСКИХ 🔥
    
    ⚠️ ВНИМАНИЕ: Это действие необратимо!
    Все текущие настройки будут заменены на дефолтные.
    
    Для подтверждения необходимо:
    1. Установить `confirm: true`
    2. Ввести `confirm_text: "RESET"` (точно, заглавными буквами)
    3. Иметь права суперюзера
    
    Пример запроса:
    ```json
    {
        "confirm": true,
        "confirm_text": "RESET"
    }
    ```
    """
    _check_superuser(current_user)
    
    if not request.confirm or request.confirm_text != "RESET":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Подтверждение сброса не получено. Установите confirm=true и confirm_text='RESET'",
        )
    
    service = SystemSettingsService(db, redis)
    settings = await service.factory_reset()
    
    return {
        "message": "✅ Настройки успешно сброшены до заводских",
        "settings": settings,
    }


@router.get(
    "/api-keys",
    summary="Получить только API-ключи"
)
async def get_api_keys(
    db: AsyncSession = Depends(get_db),
    redis: Redis = Depends(get_redis),
    current_user: User = Depends(get_current_user),
):
    """Получить только блок API-ключей (для отдельной вкладки в dashboard)."""
    _check_superuser(current_user)
    
    service = SystemSettingsService(db, redis)
    settings = await service.get_settings()
    return settings.settings.api_keys