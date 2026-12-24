# ═══════════════════════════════════════════════════════════════
# Astrix-CRM — сервис User
# backend/app/services/user_service.py
# ═══════════════════════════════════════════════════════════════

import uuid
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import hash_password, verify_password, create_token_pair
from app.repositories.user import UserRepository
from app.schemas.user import UserCreate


class UserService:
    def __init__(self, session: AsyncSession):
        self.repo = UserRepository(session)

    async def register(self, user_in: UserCreate):
        """Регистрация нового пользователя."""
        # Проверка, что email не занят
        existing = await self.repo.get_by_email(user_in.email)
        if existing:
            raise ValueError("Пользователь с таким email уже существует")
        
        # Хешируем пароль
        hashed_password = hash_password(user_in.password)
        
        # Создаём пользователя
        user_data = user_in.model_dump(exclude={"password"})
        user_data["hashed_password"] = hashed_password
        
        return await self.repo.create(user_data)

    async def authenticate(self, email: str, password: str) -> dict | None:
        """Аутентификация и выдача JWT-токенов."""
        user = await self.repo.get_by_email(email)
        if not user or not verify_password(password, user.hashed_password):
            return None
        
        # Генерируем пару токенов
        tokens = create_token_pair({"sub": str(user.id)})
        return tokens

    async def get_by_id(self, id: uuid.UUID):
        """Получить пользователя по ID."""
        return await self.repo.get(id)

