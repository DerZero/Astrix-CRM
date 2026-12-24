# ═══════════════════════════════════════════════════════════════
# Astrix-CRM — базовый репозиторий
# backend/app/repositories/base.py
# ═══════════════════════════════════════════════════════════════

import uuid
from datetime import datetime, timezone
from typing import Any, Generic, Type, TypeVar

from sqlalchemy import select, update, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.base import Base, SoftDeleteMixin

# Generic-тип для модели SQLAlchemy
ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository(Generic[ModelType]):
    """
    Базовый CRUD-репозиторий для SQLAlchemy-моделей.
    
    Использование:
        class UserRepository(BaseRepository[User]):
            model = User
    """

    model: Type[ModelType]

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get(self, id: uuid.UUID) -> ModelType | None:
        """Получить запись по ID (учитывая soft-delete)."""
        stmt = select(self.model).where(self.model.id == id)
        
        # Если модель поддерживает soft-delete — фильтруем удалённые
        if issubclass(self.model, SoftDeleteMixin):
            stmt = stmt.where(self.model.is_deleted == False)
        
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_many(
        self,
        skip: int = 0,
        limit: int = 100,
        **filters: Any
    ) -> list[ModelType]:
        """Получить список записей с фильтрацией и пагинацией."""
        stmt = select(self.model)
        
        # Применяем фильтры
        for key, value in filters.items():
            if hasattr(self.model, key) and value is not None:
                stmt = stmt.where(getattr(self.model, key) == value)
        
        # Soft-delete
        if issubclass(self.model, SoftDeleteMixin):
            stmt = stmt.where(self.model.is_deleted == False)
        
        # Пагинация
        stmt = stmt.offset(skip).limit(limit)
        
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def create(self, obj_in: dict[str, Any]) -> ModelType:
        """Создать новую запись."""
        db_obj = self.model(**obj_in)
        self.session.add(db_obj)
        await self.session.flush()
        await self.session.refresh(db_obj)
        return db_obj

    async def update(self, id: uuid.UUID, obj_in: dict[str, Any]) -> ModelType | None:
        """Обновить запись по ID."""
        db_obj = await self.get(id)
        if not db_obj:
            return None
        
        for key, value in obj_in.items():
            setattr(db_obj, key, value)
        
        await self.session.flush()
        await self.session.refresh(db_obj)
        return db_obj

    async def delete(self, id: uuid.UUID) -> bool:
        """
        Мягкое удаление (soft-delete).
        Возвращает True, если запись найдена и удалена.
        """
        if not issubclass(self.model, SoftDeleteMixin):
            # Если модель не поддерживает soft-delete — физическое удаление
            stmt = delete(self.model).where(self.model.id == id)
            result = await self.session.execute(stmt)
            return result.rowcount > 0
        
        # Soft-delete: ставим is_deleted=True и deleted_at
        stmt = (
            update(self.model)
            .where(self.model.id == id)
            .values(
                is_deleted=True,
                deleted_at=datetime.now(timezone.utc)
            )
        )
        result = await self.session.execute(stmt)
        return result.rowcount > 0

    async def count(self, **filters: Any) -> int:
        """Подсчитать количество записей."""
        from sqlalchemy import func
        
        stmt = select(func.count()).select_from(self.model)
        
        for key, value in filters.items():
            if hasattr(self.model, key) and value is not None:
                stmt = stmt.where(getattr(self.model, key) == value)
        
        if issubclass(self.model, SoftDeleteMixin):
            stmt = stmt.where(self.model.is_deleted == False)
        
        result = await self.session.execute(stmt)
        return result.scalar_one()
