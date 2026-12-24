#!/usr/bin/env bash
# ═══════════════════════════════════════════════════════════════
# Astrix-CRM Desktop — сборка для macOS (.app)
# desktop/build-macos.sh
# ═══════════════════════════════════════════════════════════════
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

echo "═══════════════════════════════════════════════════════════════"
echo "  Astrix-CRM Desktop — сборка для macOS (.app)"
echo "═══════════════════════════════════════════════════════════════"

# ─────────────────────────────────────────────────────────────
# Проверка зависимостей
# ─────────────────────────────────────────────────────────────
echo "🔍 Проверяем зависимости..."

if ! command -v cargo &>/dev/null; then
    echo "❌ Rust не установлен. Установи: brew install rust"
    exit 1
fi

if ! command -v tauri &>/dev/null; then
    echo "📦 Устанавливаем Tauri CLI..."
    cargo install tauri-cli --version "^2.0"
fi

# ─────────────────────────────────────────────────────────────
# Сборка Rust-модуля
# ─────────────────────────────────────────────────────────────
if [[ ! -f "$PROJECT_ROOT/backend/app/rust_bin/astrix_rust.dylib" ]]; then
    echo "🔨 Собираем Rust-модуль..."
    cd "$PROJECT_ROOT/rust_modules"
    ./build.sh
    cd "$SCRIPT_DIR"
fi

# ─────────────────────────────────────────────────────────────
# Подготовка backend
# ─────────────────────────────────────────────────────────────
echo "📦 Копируем backend в desktop..."
rm -rf "$SCRIPT_DIR/backend"
cp -r "$PROJECT_ROOT/backend" "$SCRIPT_DIR/backend"
rm -rf "$SCRIPT_DIR/backend/.venv"
find "$SCRIPT_DIR/backend" -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true

# ─────────────────────────────────────────────────────────────
# Сборка Tauri
# ─────────────────────────────────────────────────────────────
echo "🔨 Собираем Tauri-приложение..."
cd "$SCRIPT_DIR/src-tauri"

cargo tauri build

# ─────────────────────────────────────────────────────────────
# Результат
# ─────────────────────────────────────────────────────────────
echo ""
echo "═══════════════════════════════════════════════════════════════"
echo "✅ Сборка завершена!"
echo "═══════════════════════════════════════════════════════════════"
echo ""
echo "📦 Артефакты:"
ls -lh "$SCRIPT_DIR/src-tauri/target/release/bundle/macos/" 2>/dev/null || true
ls -lh "$SCRIPT_DIR/src-tauri/target/release/bundle/dmg/" 2>/dev/null || true
echo ""
echo "🚀 Запуск:"
echo "   open ./src-tauri/target/release/bundle/macos/Astrix CRM.app"
