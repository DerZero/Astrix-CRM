# ═══════════════════════════════════════════════════════════════
# Astrix-CRM — инициализация приложения
# backend/app/__init__.py
# ═══════════════════════════════════════════════════════════════

import sys
from pathlib import Path

# Добавляем директорию с Rust-библиотекой в путь поиска модулей
# Это гарантирует, что `import astrix_rust` сработает в любом месте приложения
RUST_BIN_DIR = Path(__file__).parent / "rust_bin"
if str(RUST_BIN_DIR) not in sys.path:
    sys.path.insert(0, str(RUST_BIN_DIR))

# Тестовый импорт для раннего обнаружения ошибок (fail-fast)
try:
    import astrix_rust
except ImportError as e:
    import warnings
    warnings.warn(f"Rust-модуль не найден: {e}. Убедитесь, что ./build.sh был успешно выполнен.")