# 🖥 Astrix CRM Desktop

Десктопное приложение Astrix CRM на базе Tauri.

## 📦 Системные требования

### Для сборки:
- **Rust** 1.75+ ([rustup.rs](https://rustup.rs/))
- **Python** 3.12+ (для backend)
- **Docker** (для PostgreSQL + Redis)
- **Tauri CLI**: `cargo install tauri-cli --version "^2.0"`

### Для запуска готового приложения:
- **Python** 3.12+ (или встроенный в бандл)
- **Docker** (для PostgreSQL + Redis)

## 🚀 Сборка

### Linux (AppImage)
```bash
cd desktop
chmod +x build-linux.sh
./build-linux.sh
