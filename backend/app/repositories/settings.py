# ═══════════════════════════════════════════════════════════════
# Astrix-CRM — репозиторий SystemSettings
# backend/app/repositories/settings.py
# ═══════════════════════════════════════════════════════════════

import uuid
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.settings import SystemSettings
from app.schemas.settings import DEFAULT_SETTINGS


class SystemSettingsRepository:
    """Репозиторий для singleton-настроек."""

    async def get(self, session: AsyncSession) -> SystemSettings | None:
        """Получить singleton-запись настроек."""
        stmt = select(SystemSettings).limit(1)
        result = await session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_or_create_default(self, session: AsyncSession) -> SystemSettings:
        """Получить настройки или создать дефолтные."""
        settings = await self.get(session)
        if settings is None:
            settings = SystemSettings(
                settings=DEFAULT_SETTINGS.copy(),
                last_modified_by="system"
            )
            session.add(settings)
            await session.flush()
            await session.refresh(settings)
        return settings

    async def update(
        self,
        session: AsyncSession,
        settings_data: dict,
        modified_by: str
    ) -> SystemSettings:
        """Обновить настройки (merge с существующими)."""
        current = await self.get_or_create_default(session)
        
        # Merge: новые значения поверх старых
        merged = {**current.settings, **settings_data}
        current.settings = merged
        current.last_modified_by = modified_by
        
        await session.flush()
        await session.refresh(current)
        return current

    async def reset_to_factory(self, session: AsyncSession) -> SystemSettings:
        """Сбросить настройки до заводских."""
        current = await self.get(session)
        
        if current is None:
            # Создаём дефолтные
            current = SystemSettings(
                settings=DEFAULT_SETTINGS.copy(),
                last_modified_by="factory_reset"
            )
            session.add(current)
        else:
            # Перезаписываем на дефолтные
            current.settings = DEFAULT_SETTINGS.copy()
            current.last_modified_by = "factory_reset"
        
        await session.flush()
        await session.refresh(current)
        return current

    async def delete_all(self, session: AsyncSession) -> None:
        """Удалить все настройки (для полного сброса)."""
        await session.execute(delete(SystemSettings))
        await session.flush()
