# ═══════════════════════════════════════════════════════════════
# Astrix-CRM — реэкспорт роутов
# backend/app/api/routes/__init__.py
# ═══════════════════════════════════════════════════════════════

from app.api.routes import auth, users, leads, deals, funnels

__all__ = ["auth", "users", "leads", "deals", "funnels"]
