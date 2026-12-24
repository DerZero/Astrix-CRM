#!/usr/bin/env bash
# ═══════════════════════════════════════════════════════════════
# Astrix-CRM Desktop — сборка для Linux (AppImage)
# desktop/build-linux.sh
# ═══════════════════════════════════════════════════════════════
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

echo "═══════════════════════════════════════════════════════════════"
echo "  Astrix-CRM Desktop — сборка для Linux (AppImage)"
echo "═══════════════════════════════════════════════════════════════"

# ─────────────────────────────────────────────────────────────
# Проверка зависимостей
# ─────────────────────────────────────────────────────────────
echo "🔍 Проверяем зависимости..."

# Rust
if ! command -v cargo &>/dev/null; then
    echo "❌ Rust не установлен. Установи: curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh"
    exit 1
fi

# Tauri CLI
if ! command -v tauri &>/dev/null; then
    echo "📦 Устанавливаем Tauri CLI..."
    cargo install tauri-cli --version "^2.0"
fi

# Системные зависимости для AppImage
if ! command -v appimagetool &>/dev/null; then
    echo "⚠️  AppImage tool не найден. Tauri скачает его автоматически."
fi

# ─────────────────────────────────────────────────────────────
# Сборка Rust-модуля (если ещё не собран)
# ─────────────────────────────────────────────────────────────
if [[ ! -f "$PROJECT_ROOT/backend/app/rust_bin/astrix_rust.so" ]]; then
    echo "🔨 Собираем Rust-модуль..."
    cd "$PROJECT_ROOT/rust_modules"
    ./build.sh
    cd "$SCRIPT_DIR"
fi

# ─────────────────────────────────────────────────────────────
# Подготовка backend для бандла
# ─────────────────────────────────────────────────────────────
echo "📦 Копируем backend в desktop..."
rm -rf "$SCRIPT_DIR/backend"
cp -r "$PROJECT_ROOT/backend" "$SCRIPT_DIR/backend"

# Удаляем лишнее из бандла
rm -rf "$SCRIPT_DIR/backend/.venv"
rm -rf "$SCRIPT_DIR/backend/__pycache__"
find "$SCRIPT_DIR/backend" -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true

# ─────────────────────────────────────────────────────────────
# Создание иконок
# ─────────────────────────────────────────────────────────────
echo "🎨 Создаём иконки..."
mkdir -p "$SCRIPT_DIR/src-tauri/icons"

# Если иконок нет — создаём заглушку
if [[ ! -f "$SCRIPT_DIR/src-tauri/icons/icon.png" ]]; then
    # Создаём простую иконку 1024x1024 (Tauri сам нарежет)
    echo "⚠️  Иконки не найдены. Tauri использует дефолтные."
    echo "💡 Помести свои иконки в desktop/src-tauri/icons/"
fi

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
ls -lh "$SCRIPT_DIR/src-tauri/target/release/bundle/appimage/" 2>/dev/null || true
ls -lh "$SCRIPT_DIR/src-tauri/target/release/bundle/deb/" 2>/dev/null || true
echo ""
echo "🚀 Запуск:"
echo "   ./src-tauri/target/release/bundle/appimage/Astrix_CRM_*.AppImage"
