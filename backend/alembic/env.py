# ═══════════════════════════════════════════════════════════════
# Astrix-CRM — окружение Alembic (Синхронное)
# backend/alembic/env.py
# ═══════════════════════════════════════════════════════════════

import os
import sys
from logging.config import fileConfig

from sqlalchemy import engine_from_config, pool
from alembic import context

# ─────────────────────────────────────────────────────────────
# Добавляем корень backend в sys.path
# ─────────────────────────────────────────────────────────────
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

# Импортируем Base и все модели, чтобы Alembic их видел
from app.models.base import Base
from app.models import (
    User, Company, Contact, Funnel, Stage, Lead, Deal
)

# ─────────────────────────────────────────────────────────────
# Alembic Config
# ─────────────────────────────────────────────────────────────
config = context.config

# ЖЁСТКО ПРОПИСЫВАЕМ URL с правильным драйвером psycopg (v3)
# Это исключает любые сюрпризы из переменных окружения
DATABASE_URL_SYNC = "postgresql+psycopg://astrix:astrix_dev_password_change_me@localhost:5432/astrix_crm"
config.set_main_option("sqlalchemy.url", DATABASE_URL_SYNC)

# Настраиваем логирование
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Метаданные для автогенерации миграций
target_metadata = Base.metadata

# ─────────────────────────────────────────────────────────────
# Offline mode
# ─────────────────────────────────────────────────────────────
def run_migrations_offline() -> None:
    """Запуск миграций в 'offline' режиме."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()

# ─────────────────────────────────────────────────────────────
# Online mode (Синхронный)
# ─────────────────────────────────────────────────────────────
def run_migrations_online() -> None:
    """Запуск миграций в 'online' режиме."""
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
        )

        with context.begin_transaction():
            context.run_migrations()

# ─────────────────────────────────────────────────────────────
# Dispatch
# ─────────────────────────────────────────────────────────────
if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()