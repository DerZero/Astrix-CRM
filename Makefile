# ═══════════════════════════════════════════════════════════════
# Astrix-CRM — Makefile
# Использование: make <command>
# ═══════════════════════════════════════════════════════════════

SHELL := /bin/bash
.DEFAULT_GOAL := help
.PHONY: help build-rust up down migrate logs test-rust test-backend clean lint

# ─────────────────────────────────────────────────────────────
# Переменные
# ─────────────────────────────────────────────────────────────
PYTHON     := python3.12
COMPOSE    := docker compose
RUST_DIR   := rust_modules
BACKEND_DIR:= backend

# ─────────────────────────────────────────────────────────────
# Помощь
# ─────────────────────────────────────────────────────────────
help: ## Показать список команд
	@echo "═══════════════════════════════════════════════════════════════"
	@echo "  Astrix-CRM — доступные команды"
	@echo "═══════════════════════════════════════════════════════════════"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-18s\033[0m %s\n", $$1, $$2}'

# ─────────────────────────────────────────────────────────────
# Rust-модуль
# ─────────────────────────────────────────────────────────────
build-rust: ## Собрать Rust-модуль через maturin
	@echo "🔨 Собираем Rust-модуль..."
	@cd $(RUST_DIR) && ./build.sh

test-rust: ## Smoke-test Rust-модуля
	@echo "🧪 Smoke-test Rust-модуля..."
	@cd $(RUST_DIR) && ./build.sh --smoke-only

# ─────────────────────────────────────────────────────────────
# Docker
# ─────────────────────────────────────────────────────────────
up: ## Поднять postgres + redis
	$(COMPOSE) up -d postgres redis
	@echo "✅ Инфраструктура поднята"
	@echo "   Postgres: localhost:5432"
	@echo "   Redis:    localhost:6379"

up-dev: ## Поднять всё + pgAdmin (dev-профиль)
	$(COMPOSE) --profile dev --profile full up -d
	@echo "✅ Все сервисы подняты"
	@echo "   Backend: http://localhost:8000"
	@echo "   Docs:    http://localhost:8000/docs"
	@echo "   pgAdmin: http://localhost:5050"

down: ## Остановить все сервисы
	$(COMPOSE) down
	@echo "🛑 Сервисы остановлены"

down-volumes: ## Остановить и удалить volumes (⚠️ данные БД пропадут!)
	@read -p "Удалить volumes? Это удалит данные БД! [y/N] " resp; \
	if [ "$$resp" = "y" ] || [ "$$resp" = "Y" ]; then \
		$(COMPOSE) down -v; \
		echo "🗑 Volumes удалены"; \
	else \
		echo "Отменено"; \
	fi

logs: ## Логи всех запущенных сервисов
	$(COMPOSE) logs -f

logs-backend: ## Логи только backend
	$(COMPOSE) logs -f backend

# ─────────────────────────────────────────────────────────────
# Миграции (локально)
# ─────────────────────────────────────────────────────────────
migrate: ## Применить Alembic-миграции локально
	@echo "🗄 Применяем миграции..."
	@cd $(BACKEND_DIR) && \
		source .venv/bin/activate 2>/dev/null || true && \
		alembic upgrade head

migrate-new: ## Создать новую миграцию (usage: make migrate-new MSG="add users table")
	@cd $(BACKEND_DIR) && \
		source .venv/bin/activate 2>/dev/null || true && \
		alembic revision --autogenerate -m "$(MSG)"

# ─────────────────────────────────────────────────────────────
# Тесты
# ─────────────────────────────────────────────────────────────
test-backend: ## Запустить pytest для backend
	@cd $(BACKEND_DIR) && \
		source .venv/bin/activate 2>/dev/null || true && \
		pytest -v

# ─────────────────────────────────────────────────────────────
# Линтинг
# ─────────────────────────────────────────────────────────────
lint: ## Прогнать ruff + mypy
	@cd $(BACKEND_DIR) && \
		source .venv/bin/activate 2>/dev/null || true && \
		ruff check app/ && \
		ruff format --check app/ && \
		mypy app/

format: ## Автоформатирование кода
	@cd $(BACKEND_DIR) && \
		source .venv/bin/activate 2>/dev/null || true && \
		ruff check --fix app/ && \
		ruff format app/

# ─────────────────────────────────────────────────────────────
# Очистка
# ─────────────────────────────────────────────────────────────
clean: ## Очистить кэш Python и Rust
	@echo "🧹 Чистим..."
	@find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	@find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	@find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true
	@find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true
	@cd $(RUST_DIR) && cargo clean 2>/dev/null || true
	@echo "✅ Очистка завершена"
