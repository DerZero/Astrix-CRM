#!/usr/bin/env bash
# ═══════════════════════════════════════════════════════════════
# Astrix-CRM — универсальный smoke-test по блокам
# Использование: ./scripts/smoke_test.sh <номер_блока>
# ═══════════════════════════════════════════════════════════════
set -euo pipefail

BLOCK="${1:-all}"
ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT_DIR"

PASS=0
FAIL=0

check() {
  local desc="$1"; shift
  if "$@" >/dev/null 2>&1; then
    echo "  ✅ $desc"
    ((PASS++))
  else
    echo "  ❌ $desc"
    ((FAIL++))
  fi
}

check_file() {
  local path="$1"
  check "Файл существует: $path" test -f "$path"
}

check_dir() {
  local path="$1"
  check "Директория существует: $path" test -d "$path"
}

check_contains() {
  local file="$1"; local pattern="$2"; local desc="${3:-}"
  check "${desc:-$file содержит '$pattern'}" grep -qF "$pattern" "$file"
}

# ─────────────────────────────────────────────────────────────
# Блок 1: Корневые конфиги
# ─────────────────────────────────────────────────────────────
test_block_1() {
  echo "═══════════════════════════════════════════════════════════════"
  echo "  Блок 1: Корневые конфиги"
  echo "═══════════════════════════════════════════════════════════════"

  check_file "README.md"
  check_file ".env.example"
  check_file "docker-compose.yml"
  check_file ".gitignore"
  check_file ".dockerignore"
  check_file "Makefile"

  echo ""
  echo "  [docker-compose.yml]"
  check "Валиден (docker compose config)" docker compose config
  check_contains "docker-compose.yml" "postgres:"
  check_contains "docker-compose.yml" "redis:"
  check_contains "docker-compose.yml" "backend:"
  check_contains "docker-compose.yml" "healthcheck:"

  echo ""
  echo "  [.env.example]"
  for key in POSTGRES_DB POSTGRES_USER POSTGRES_PASSWORD REDIS_HOST SECRET_KEY DATABASE_URL; do
    check ".env.example содержит $key" grep -q "^${key}=" .env.example
  done

  echo ""
  echo "  [.gitignore]"
  for pattern in ".env" ".venv/" "target/" "backend/app/rust_bin/*.so"; do
    check ".gitignore содержит '$pattern'" grep -qF "$pattern" .gitignore
  done

  echo ""
  echo "  [Makefile]"
  check "make help работает" make help
}

# ─────────────────────────────────────────────────────────────
# Диспетчер
# ─────────────────────────────────────────────────────────────
case "$BLOCK" in
  1)     test_block_1 ;;
  all)   test_block_1 ;;  # позже добавим 2, 3, ...
  *)
    echo "❓ Неизвестный блок: $BLOCK"
    echo "   Доступные: 1, all"
    exit 1
    ;;
esac

# ─────────────────────────────────────────────────────────────
# Итог
# ─────────────────────────────────────────────────────────────
echo ""
echo "═══════════════════════════════════════════════════════════════"
echo "  Итог: ✅ пройдено: $PASS  |  ❌ провалено: $FAIL"
echo "═══════════════════════════════════════════════════════════════"

[ "$FAIL" -eq 0 ] && exit 0 || exit 1
