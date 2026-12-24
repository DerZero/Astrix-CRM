# ═══════════════════════════════════════════════════════════════
# Astrix-CRM Desktop — сборка для Windows (.exe)
# desktop/build-windows.ps1
# ═══════════════════════════════════════════════════════════════

$ErrorActionPreference = "Stop"

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$ProjectRoot = Split-Path -Parent $ScriptDir

Write-Host "═══════════════════════════════════════════════════════════════"
Write-Host "  Astrix-CRM Desktop — сборка для Windows (.exe)"
Write-Host "═══════════════════════════════════════════════════════════════"

# ─────────────────────────────────────────────────────────────
# Проверка зависимостей
# ─────────────────────────────────────────────────────────────
Write-Host "🔍 Проверяем зависимости..."

if (-not (Get-Command cargo -ErrorAction SilentlyContinue)) {
    Write-Host "❌ Rust не установлен. Установи: https://rustup.rs/"
    exit 1
}

if (-not (Get-Command tauri -ErrorAction SilentlyContinue)) {
    Write-Host "📦 Устанавливаем Tauri CLI..."
    cargo install tauri-cli --version "^2.0"
}

# ─────────────────────────────────────────────────────────────
# Сборка Rust-модуля
# ─────────────────────────────────────────────────────────────
$RustBinPath = Join-Path $ProjectRoot "backend\app\rust_bin\astrix_rust.pyd"
if (-not (Test-Path $RustBinPath)) {
    Write-Host "🔨 Собираем Rust-модуль..."
    Set-Location (Join-Path $ProjectRoot "rust_modules")
    .\build.sh  # Или build.bat если есть
    Set-Location $ScriptDir
}

# ─────────────────────────────────────────────────────────────
# Подготовка backend
# ─────────────────────────────────────────────────────────────
Write-Host "📦 Копируем backend в desktop..."
$BackendDest = Join-Path $ScriptDir "backend"
if (Test-Path $BackendDest) {
    Remove-Item -Recurse -Force $BackendDest
}
Copy-Item -Recurse (Join-Path $ProjectRoot "backend") $BackendDest
Remove-Item -Recurse -Force (Join-Path $BackendDest ".venv") -ErrorAction SilentlyContinue
Get-ChildItem -Path $BackendDest -Recurse -Directory -Filter "__pycache__" | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue

# ─────────────────────────────────────────────────────────────
# Сборка Tauri
# ─────────────────────────────────────────────────────────────
Write-Host "🔨 Собираем Tauri-приложение..."
Set-Location (Join-Path $ScriptDir "src-tauri")

cargo tauri build

# ─────────────────────────────────────────────────────────────
# Результат
# ─────────────────────────────────────────────────────────────
Write-Host ""
Write-Host "═══════════════════════════════════════════════════════════════"
Write-Host "✅ Сборка завершена!"
Write-Host "═══════════════════════════════════════════════════════════════"
Write-Host ""
Write-Host "📦 Артефакты:"
Get-ChildItem -Path ".\target\release\bundle\msi\" -ErrorAction SilentlyContinue
Get-ChildItem -Path ".\target\release\bundle\nsis\" -ErrorAction SilentlyContinue
Write-Host ""
Write-Host "🚀 Запуск:"
Write-Host "   .\target\release\bundle\nsis\Astrix_CRM_*.exe"
