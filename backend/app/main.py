# ═══════════════════════════════════════════════════════════════
# Astrix-CRM — точка входа FastAPI
# backend/app/main.py
# ═══════════════════════════════════════════════════════════════

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from app.core.config import settings
from app.core.database import close_db, init_db

# Импорт роутов
from app.api.routes import auth, users, leads, deals, funnels, settings as settings_routes

# ─────────────────────────────────────────────────────────────
# Lifespan (startup/shutdown)
# ─────────────────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle-хуки FastAPI: startup и shutdown."""
    print(f"🚀 Запускаем {settings.APP_NAME} v{settings.APP_VERSION}")
    print(f"📍 Окружение: {settings.APP_ENV}")
    
    if settings.APP_ENV == "development":
        print("🗄 Инициализация БД (dev-режим)...")
        await init_db()
    
    yield
    
    print("🛑 Завершаем работу...")
    await close_db()
    print("✅ Соединения закрыты")


# ─────────────────────────────────────────────────────────────
# Создание приложения
# ─────────────────────────────────────────────────────────────

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Гибридная CRM-система на Python + Rust",
    lifespan=lifespan,
    docs_url="/docs" if settings.APP_DEBUG else None,
    redoc_url="/redoc" if settings.APP_DEBUG else None,
)

# ─────────────────────────────────────────────────────────────
# Middleware
# ─────────────────────────────────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─────────────────────────────────────────────────────────────
# Статические файлы (dashboard)
# ─────────────────────────────────────────────────────────────

STATIC_DIR = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

# ─────────────────────────────────────────────────────────────
# Роуты
# ─────────────────────────────────────────────────────────────

@app.get("/")
async def root():
    """Главная страница — dashboard."""
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
async def health_check():
    """Health-check для Docker/Kubernetes."""
    return {"status": "healthy"}


# Регистрация API-роутов
API_PREFIX = "/api/v1"
app.include_router(auth.router, prefix=API_PREFIX)
app.include_router(users.router, prefix=API_PREFIX)
app.include_router(leads.router, prefix=API_PREFIX)
app.include_router(deals.router, prefix=API_PREFIX)
app.include_router(funnels.router, prefix=API_PREFIX)
app.include_router(settings_routes.router, prefix=API_PREFIX)

# ─────────────────────────────────────────────────────────────
# Запуск (для локальной разработки)
# ─────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.APP_HOST,
        port=settings.APP_PORT,
        reload=settings.APP_DEBUG,
    )