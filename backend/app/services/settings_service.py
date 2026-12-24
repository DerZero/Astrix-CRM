# ═══════════════════════════════════════════════════════════════
# Astrix-CRM — сервис SystemSettings (с Redis-кэшем)
# backend/app/services/settings_service.py
# ═══════════════════════════════════════════════════════════════

import json
from sqlalchemy.ext.asyncio import AsyncSession
from redis.asyncio import Redis

from app.repositories.settings import SystemSettingsRepository
from app.schemas.settings import (
    SystemSettingsData,
    SystemSettingsResponse,
    DEFAULT_SETTINGS,
)
from app.models.settings import SystemSettings


# Ключ в Redis для кэша настроек
SETTINGS_CACHE_KEY = "astrix:system_settings"
CACHE_TTL_SECONDS = 300  # 5 минут


class SystemSettingsService:
    """Сервис системных настроек с Redis-кэшем."""

    def __init__(self, session: AsyncSession, redis: Redis | None = None):
        self.session = session
        self.redis = redis
        self.repo = SystemSettingsRepository()

    async def _invalidate_cache(self) -> None:
        """Инвалидировать кэш в Redis."""
        if self.redis:
            try:
                await self.redis.delete(SETTINGS_CACHE_KEY)
            except Exception as e:
                # Redis недоступен — не критично, просто работаем без кэша
                print(f"⚠️ Redis cache invalidation failed: {e}")

    async def _cache_settings(self, settings_data: dict) -> None:
        """Сохранить настройки в Redis-кэш."""
        if self.redis:
            try:
                await self.redis.set(
                    SETTINGS_CACHE_KEY,
                    json.dumps(settings_data),
                    ex=CACHE_TTL_SECONDS
                )
            except Exception as e:
                print(f"⚠️ Redis cache set failed: {e}")

    async def _get_from_cache(self) -> dict | None:
        """Получить настройки из Redis-кэша."""
        if self.redis:
            try:
                cached = await self.redis.get(SETTINGS_CACHE_KEY)
                if cached:
                    return json.loads(cached)
            except Exception as e:
                print(f"⚠️ Redis cache get failed: {e}")
        return None

    async def get_settings(self) -> SystemSettingsResponse:
        """
        Получить текущие настройки.
        
        Приоритет:
        1. Redis-кэш (если включён и доступен)
        2. БД
        3. Дефолтные значения (если ничего нет)
        """
        # 1. Пытаемся достать из кэша
        cached = await self._get_from_cache()
        if cached:
            # Восстанавливаем объект из кэша
            return SystemSettingsResponse(
                id=cached.get("id", "00000000-0000-0000-0000-000000000000"),
                schema_version=cached.get("schema_version", 1),
                settings=cached.get("settings", DEFAULT_SETTINGS),
                last_modified_by=cached.get("last_modified_by"),
                updated_at=cached.get("updated_at", "2024-01-01T00:00:00Z"),
            )

        # 2. Достаём из БД
        db_settings = await self.repo.get_or_create_default(self.session)
        
        # 3. Сохраняем в кэш
        await self._cache_settings(self._to_cache_dict(db_settings))
        
        return self._to_response(db_settings)

    async def update_settings(
        self,
        updates: dict,
        modified_by: str
    ) -> SystemSettingsResponse:
        """
        Обновить настройки (частичное обновление).
        
        Args:
            updates: Словарь с изменяемыми полями
            modified_by: Email пользователя, который изменил
        
        Returns:
            Обновлённые настройки
        """
        # Валидируем входящие данные через Pydantic
        try:
            # Merge с дефолтами, чтобы отловить неизвестные поля
            test_data = {**DEFAULT_SETTINGS, **updates}
            SystemSettingsData(**test_data)
        except Exception as e:
            raise ValueError(f"Невалидные данные настроек: {e}")

        # Обновляем в БД
        db_settings = await self.repo.update(self.session, updates, modified_by)
        
        # Инвалидируем кэш
        await self._invalidate_cache()
        
        # Сохраняем новое значение в кэш
        await self._cache_settings(self._to_cache_dict(db_settings))
        
        return self._to_response(db_settings)

    async def factory_reset(self) -> SystemSettingsResponse:
        """
        Сброс настроек до заводских.
        
        Полностью заменяет все настройки на DEFAULT_SETTINGS.
        """
        db_settings = await self.repo.reset_to_factory(self.session)
        
        # Инвалидируем кэш
        await self._invalidate_cache()
        
        # Сохраняем дефолты в кэш
        await self._cache_settings(self._to_cache_dict(db_settings))
        
        return self._to_response(db_settings)

    async def get_single(self, key: str):
        """Получить одно значение настройки по ключу."""
        settings = await self.get_settings()
        return settings.settings.model_dump().get(key)

    async def set_single(self, key: str, value, modified_by: str):
        """Установить одно значение настройки."""
        return await self.update_settings({key: value}, modified_by)

    # ─────────────────────────────────────────────────────────
    # Вспомогательные методы
    # ─────────────────────────────────────────────────────────
    
    def _to_response(self, db_settings: SystemSettings) -> SystemSettingsResponse:
        """Конвертировать БД-модель в Response-схему."""
        return SystemSettingsResponse(
            id=db_settings.id,
            schema_version=db_settings.schema_version,
            settings=SystemSettingsData(**db_settings.settings),
            last_modified_by=db_settings.last_modified_by,
            updated_at=db_settings.updated_at,
        )

    def _to_cache_dict(self, db_settings: SystemSettings) -> dict:
        """Конвертировать в словарь для кэша."""
        return {
            "id": str(db_settings.id),
            "schema_version": db_settings.schema_version,
            "settings": db_settings.settings,
            "last_modified_by": db_settings.last_modified_by,
            "updated_at": db_settings.updated_at.isoformat(),
        }
