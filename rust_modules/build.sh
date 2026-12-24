#!/usr/bin/env bash
# ═══════════════════════════════════════════════════════════════
# Astrix-CRM — сборка Rust-модуля через maturin
# build.sh
#
# Особенности:
#   - Идемпотентный (можно запускать многократно)
#   - Самодостаточный (сам создаёт venv, ставит зависимости)
#   - Совместим с PEP 668 (Arch Linux, Ubuntu 23.04+)
#   - Автоматически делает cargo clean при смене Python
#   - Поддерживает Python 3.12, 3.13, 3.14+ (автодетект)
#   - Копирует артефакт в backend/app/rust_bin/
#     (с переименованием libastrix_rust.so → astrix_rust.so)
#   - Запускает smoke-test в конце
#
# Переменные окружения:
#   ASTRIX_PYTHON_VERSION  — жёстко задать версию (например, "3.14")
#                            Если не задана — автодетект лучшей
#
# Использование:
#   ./build.sh              # полная сборка (release)
#   ./build.sh --smoke-only # только smoke-test
#   ./build.sh --dev        # dev-сборка (быстрее)
#   ASTRIX_PYTHON_VERSION=3.12 ./build.sh  # жёстко 3.12
# ═══════════════════════════════════════════════════════════════
set -euo pipefail

# ─────────────────────────────────────────────────────────────
# Константы
# ─────────────────────────────────────────────────────────────
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
RUST_DIR="$SCRIPT_DIR"
BACKEND_BIN_DIR="$PROJECT_ROOT/backend/app/rust_bin"
VENV_DIR="$RUST_DIR/.venv"
PYTHON_MARKER="$RUST_DIR/.python_version"

# Поддерживаемые версии Python (от новой к старой — приоритет)
SUPPORTED_VERSIONS=("3.14" "3.13" "3.12")

# Режимы
MODE="release"
SMOKE_ONLY=false

# ─────────────────────────────────────────────────────────────
# Парсинг аргументов
# ─────────────────────────────────────────────────────────────
for arg in "$@"; do
  case "$arg" in
    --smoke-only) SMOKE_ONLY=true ;;
    --release)    MODE="release" ;;
    --dev)        MODE="dev" ;;
    -h|--help)
      echo "Использование: $0 [--release|--dev|--smoke-only]"
      echo ""
      echo "Переменные окружения:"
      echo "  ASTRIX_PYTHON_VERSION  Жёстко задать версию (3.12|3.13|3.14)"
      exit 0
      ;;
    *)
      echo "❌ Неизвестный аргумент: $arg"
      exit 1
      ;;
  esac
done

# ─────────────────────────────────────────────────────────────
# Цветной вывод
# ─────────────────────────────────────────────────────────────
info()  { echo -e "\033[1;34m[INFO]\033[0m  $*"; }
ok()    { echo -e "\033[1;32m[OK]\033[0m    $*"; }
warn()  { echo -e "\033[1;33m[WARN]\033[0m  $*"; }
err()   { echo -e "\033[1;31m[ERR]\033[0m   $*" >&2; }

# ─────────────────────────────────────────────────────────────
# Проверка конкретной версии Python
# ─────────────────────────────────────────────────────────────
check_python_version() {
  local py="$1"
  local required_major="$2"
  local required_minor="$3"

  if ! command -v "$py" &>/dev/null; then
    return 1
  fi

  local ver
  ver="$("$py" -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")' 2>/dev/null)" || return 1
  local major minor
  major="${ver%%.*}"
  minor="${ver#*.}"

  [[ "$major" -eq "$required_major" && "$minor" -eq "$required_minor" ]]
}

# ─────────────────────────────────────────────────────────────
# Поиск Python — жёсткий или автодетект
# ─────────────────────────────────────────────────────────────
find_python() {
  # Если задана жёсткая версия через ENV
  if [[ -n "${ASTRIX_PYTHON_VERSION:-}" ]]; then
    local major minor
    major="${ASTRIX_PYTHON_VERSION%%.*}"
    minor="${ASTRIX_PYTHON_VERSION#*.}"
    local candidates=("python${major}.${minor}" "python${major}" "python")
    for py in "${candidates[@]}"; do
      if check_python_version "$py" "$major" "$minor"; then
        echo "$py"
        return 0
      fi
    done
    err "Python $ASTRIX_PYTHON_VERSION не найден!"
    return 1
  fi

  # Автодетект: ищем лучшую из поддерживаемых (3.14 > 3.13 > 3.12)
  for ver in "${SUPPORTED_VERSIONS[@]}"; do
    local major minor
    major="${ver%%.*}"
    minor="${ver#*.}"
    local candidates=("python${major}.${minor}" "python${major}" "python")
    for py in "${candidates[@]}"; do
      if check_python_version "$py" "$major" "$minor"; then
        echo "$py"
        return 0
      fi
    done
  done

  return 1
}

# ─────────────────────────────────────────────────────────────
# Проверка Rust toolchain
# ─────────────────────────────────────────────────────────────
check_rust() {
  if ! command -v rustc &>/dev/null; then
    err "Rust не установлен. Установи: curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh"
    exit 1
  fi
  if ! command -v cargo &>/dev/null; then
    err "Cargo не найден"
    exit 1
  fi
  ok "Rust: $(rustc --version)"
}

# ─────────────────────────────────────────────────────────────
# Создание/активация venv (PEP 668 safe)
# ─────────────────────────────────────────────────────────────
setup_venv() {
  local py="$1"
  local py_full_version
  py_full_version="$("$py" --version 2>&1)"
  info "Python: $py ($py_full_version)"

  # Если venv уже есть, но для другого Python — пересоздаём
  if [[ -d "$VENV_DIR" ]]; then
    local venv_python
    if [[ -f "$VENV_DIR/bin/python" ]]; then
      venv_python="$("$VENV_DIR/bin/python" -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")' 2>/dev/null || echo "unknown")"
      local target_python
      target_python="$("$py" -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')"
      if [[ "$venv_python" != "$target_python" ]]; then
        warn "venv был для Python $venv_python, пересоздаю для $target_python"
        rm -rf "$VENV_DIR"
      fi
    fi
  fi

  if [[ ! -d "$VENV_DIR" ]]; then
    info "Создаю venv в $VENV_DIR"
    "$py" -m venv "$VENV_DIR"
  fi

  # shellcheck disable=SC1091
  source "$VENV_DIR/bin/activate"
  ok "venv активирован: $VIRTUAL_ENV"
}

# ─────────────────────────────────────────────────────────────
# Установка maturin и зависимостей
# ─────────────────────────────────────────────────────────────
install_deps() {
  info "Обновляю pip..."
  python -m pip install --quiet --upgrade pip

  info "Устанавливаю maturin >=1.16..."
  python -m pip install --quiet "maturin>=1.16,<2.0"
  ok "maturin: $(maturin --version)"
}

# ─────────────────────────────────────────────────────────────
# Детектор смены Python — cargo clean при необходимости
# ─────────────────────────────────────────────────────────────
check_python_changed() {
  local current
  current="$(python -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro} {sys.executable}")')"

  if [[ -f "$PYTHON_MARKER" ]]; then
    local saved
    saved="$(cat "$PYTHON_MARKER")"
    if [[ "$saved" != "$current" ]]; then
      warn "Python изменился!"
      warn "  Было: $saved"
      warn "  Стало: $current"
      warn "Запускаю cargo clean..."
      cargo clean --quiet
      ok "cargo clean завершён"
    else
      ok "Python не менялся: $current"
    fi
  else
    info "Первый запуск — сохраняю маркер Python"
  fi

  echo "$current" > "$PYTHON_MARKER"
}

# ─────────────────────────────────────────────────────────────
# Сборка через maturin
# ─────────────────────────────────────────────────────────────
build_module() {
  cd "$RUST_DIR"

  # ABI3 forward compatibility — критично для работы на Python 3.12+
  export PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1

  if [[ "$MODE" == "release" ]]; then
    info "Сборка в режиме RELEASE (может занять 1-3 минуты)..."
    maturin build --release
  else
    info "Сборка в режиме DEV..."
    maturin build
  fi

  ok "Сборка завершена"
}

# ─────────────────────────────────────────────────────────────
# Копирование артефакта в backend/app/rust_bin/
# На Linux Rust добавляет префикс 'lib' к cdylib,
# но Python ищет модуль без этого префикса → переименовываем.
# ─────────────────────────────────────────────────────────────
copy_artifact() {
  mkdir -p "$BACKEND_BIN_DIR"

  local target_dir
  if [[ "$MODE" == "release" ]]; then
    target_dir="$RUST_DIR/target/release"
  else
    target_dir="$RUST_DIR/target/debug"
  fi

  # Ищем собранный артефакт (с префиксом lib или без)
  local artifact
  artifact="$(find "$target_dir" -maxdepth 1 \( -name '*astrix_rust*.so' -o -name '*astrix_rust*.pyd' -o -name '*astrix_rust*.dylib' -o -name '*astrix_rust*.dll' \) | head -n1)"

  if [[ -z "$artifact" ]]; then
    err "Артефакт не найден в $target_dir"
    ls -la "$target_dir"
    exit 1
  fi

  # Определяем каноническое имя модуля в зависимости от ОС
  local dest_name
  case "$(uname -s)" in
    Darwin)
      dest_name="astrix_rust.so"       # macOS: maturin даёт .so
      ;;
    MINGW*|MSYS*|CYGWIN*)
      dest_name="astrix_rust.pyd"      # Windows
      ;;
    *)
      dest_name="astrix_rust.so"       # Linux
      ;;
  esac

  # Удаляем старые артефакты (чтобы не было мусора)
  find "$BACKEND_BIN_DIR" -maxdepth 1 \( -name 'astrix_rust*.so' -o -name 'astrix_rust*.pyd' -o -name 'astrix_rust*.dylib' -o -name 'libastrix_rust*' \) -delete

  # Копируем с переименованием в каноническое имя
  cp -v "$artifact" "$BACKEND_BIN_DIR/$dest_name"
  ok "Артефакт скопирован: $BACKEND_BIN_DIR/$dest_name"

  touch "$BACKEND_BIN_DIR/.gitkeep"
}

# ─────────────────────────────────────────────────────────────
# Smoke-test
# ─────────────────────────────────────────────────────────────
run_smoke_test() {
  info "Запускаю smoke-test..."

  # Безопасно добавляем rust_bin в PYTHONPATH (если переменная не задана — подставляем пусто)
  export PYTHONPATH="$BACKEND_BIN_DIR:${PYTHONPATH:-}"

  python - <<'PYEOF'
import sys
try:
    import astrix_rust
except ImportError as e:
    print(f"❌ Не удалось импортировать astrix_rust: {e}")
    sys.exit(1)

print(f"  📦 astrix_rust v{astrix_rust.__version__}")
print(f"  🐍 Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")

errors = []

# 1. validate_email
try:
    assert astrix_rust.validate_email("user@example.com") is True
    assert astrix_rust.validate_email("bad-email") is False
    assert astrix_rust.validate_email("") is False
    print("  ✅ validate_email")
except Exception as e:
    errors.append(f"validate_email: {e}")
    print(f"  ❌ validate_email: {e}")

# 2. validate_phone
try:
    assert astrix_rust.validate_phone("+79991234567") is True
    assert astrix_rust.validate_phone("123") is False
    print("  ✅ validate_phone")
except Exception as e:
    errors.append(f"validate_phone: {e}")
    print(f"  ❌ validate_phone: {e}")

# 3. validate_deal_amount
try:
    assert astrix_rust.validate_deal_amount(1000.0) is True
    assert astrix_rust.validate_deal_amount(-1.0) is False
    assert astrix_rust.validate_deal_amount(0.0) is False
    print("  ✅ validate_deal_amount")
except Exception as e:
    errors.append(f"validate_deal_amount: {e}")
    print(f"  ❌ validate_deal_amount: {e}")

# 4. batch_validate_leads
try:
    leads = [
        {"email": "a@b.com", "phone": "+79991234567", "deal_amount": 100.0},
        {"email": "bad", "phone": "123", "deal_amount": -5.0},
    ]
    results = astrix_rust.batch_validate_leads(leads)
    assert len(results) == 2
    assert results[0]["valid"] is True
    assert results[1]["valid"] is False
    print("  ✅ batch_validate_leads")
except Exception as e:
    errors.append(f"batch_validate_leads: {e}")
    print(f"  ❌ batch_validate_leads: {e}")

# 5. calculate_conversion
try:
    assert astrix_rust.calculate_conversion(100, 25) == 25.0
    assert astrix_rust.calculate_conversion(0, 0) == 0.0
    print("  ✅ calculate_conversion")
except Exception as e:
    errors.append(f"calculate_conversion: {e}")
    print(f"  ❌ calculate_conversion: {e}")

# 6. compute_funnel_metrics
try:
    deals = [
        {"amount": 1000.0, "status": "won"},
        {"amount": 2000.0, "status": "won"},
        {"amount": 500.0, "status": "lost"},
    ]
    metrics = astrix_rust.compute_funnel_metrics(deals)
    assert metrics["win_rate"] > 0
    assert metrics["total_amount"] > 0
    print("  ✅ compute_funnel_metrics")
except Exception as e:
    errors.append(f"compute_funnel_metrics: {e}")
    print(f"  ❌ compute_funnel_metrics: {e}")

# 7. sort_deals_by_stage
try:
    stages = ["new", "qualified", "proposal", "won", "lost"]
    deals = [
        {"id": 1, "stage": "won"},
        {"id": 2, "stage": "new"},
        {"id": 3, "stage": "proposal"},
    ]
    sorted_deals = astrix_rust.sort_deals_by_stage(deals, stages)
    assert sorted_deals[0]["stage"] == "new"
    assert sorted_deals[1]["stage"] == "proposal"
    assert sorted_deals[2]["stage"] == "won"
    print("  ✅ sort_deals_by_stage")
except Exception as e:
    errors.append(f"sort_deals_by_stage: {e}")
    print(f"  ❌ sort_deals_by_stage: {e}")

if errors:
    print(f"\n❌ Smoke-test провален: {len(errors)} ошибок")
    sys.exit(1)
else:
    print("\n✅ Все smoke-тесты пройдены")
PYEOF
}

# ─────────────────────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────────────────────
main() {
  echo "═══════════════════════════════════════════════════════════════"
  echo "  Astrix-CRM — сборка Rust-модуля"
  echo "═══════════════════════════════════════════════════════════════"

  check_rust

  local py
  py="$(find_python)" || {
    err "Ни один из поддерживаемых Python не найден!"
    err "Нужен Python ${SUPPORTED_VERSIONS[*]// /, }"
    err ""
    err "Arch Linux:  sudo pacman -S python"
    err "Через pyenv: pyenv install 3.14 && pyenv global 3.14"
    exit 1
  }

  setup_venv "$py"
  install_deps
  check_python_changed

  if [[ "$SMOKE_ONLY" == "true" ]]; then
    info "Режим --smoke-only: пропускаю сборку"
  else
    build_module
    copy_artifact
  fi

  run_smoke_test

  echo ""
  echo "═══════════════════════════════════════════════════════════════"
  ok "🎉 Сборка завершена успешно!"
  echo "═══════════════════════════════════════════════════════════════"
}

main "$@"