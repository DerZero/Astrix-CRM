# ═══════════════════════════════════════════════════════════════
# Astrix-CRM — безопасность (JWT, пароли)
# backend/app/core/security.py
#
# JWT-токены, хеширование паролей, проверка прав
# ═══════════════════════════════════════════════════════════════

from datetime import datetime, timedelta, timezone

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import settings

# ─────────────────────────────────────────────────────────────
# Хеширование паролей
# ─────────────────────────────────────────────────────────────

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """Хеширует пароль с помощью bcrypt."""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Проверяет пароль против хеша."""
    return pwd_context.verify(plain_password, hashed_password)


# ─────────────────────────────────────────────────────────────
# JWT-токены
# ─────────────────────────────────────────────────────────────

def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    """
    Создаёт JWT access-токен.
    
    Args:
        data: Данные для payload (например, {"sub": user_id})
        expires_delta: Время жизни токена (по умолчанию — из конфига)
    
    Returns:
        Закодированный JWT-токен
    """
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire, "type": "access"})
    
    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY.get_secret_value(),
        algorithm=settings.ALGORITHM,
    )
    
    return encoded_jwt


def create_refresh_token(data: dict, expires_delta: timedelta | None = None) -> str:
    """
    Создаёт JWT refresh-токен.
    
    Args:
        data: Данные для payload (например, {"sub": user_id})
        expires_delta: Время жизни токена (по умолчанию — из конфига)
    
    Returns:
        Закодированный JWT-токен
    """
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    
    to_encode.update({"exp": expire, "type": "refresh"})
    
    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY.get_secret_value(),
        algorithm=settings.ALGORITHM,
    )
    
    return encoded_jwt


def decode_token(token: str) -> dict | None:
    """
    Декодирует JWT-токен.
    
    Args:
        token: JWT-токен
    
    Returns:
        Payload (dict) или None, если токен невалиден
    """
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY.get_secret_value(),
            algorithms=[settings.ALGORITHM],
        )
        return payload
    except JWTError:
        return None


def create_token_pair(data: dict) -> dict[str, str]:
    """
    Создаёт пару токенов (access + refresh).
    
    Args:
        data: Данные для payload (например, {"sub": user_id})
    
    Returns:
        {"access_token": "...", "refresh_token": "...", "token_type": "bearer"}
    """
    access_token = create_access_token(data)
    refresh_token = create_refresh_token(data)
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
    }
