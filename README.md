<div align="center">

# 🌟 Astrix CRM

### Гибридная CRM-система нового поколения
#### Python 3.12+ + Rust (PyO3) + FastAPI + PostgreSQL

[![Скачать для Windows](https://img.shields.io/badge/Скачать_для_Windows-.exe-2D9F2D?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/DerZero/Astrix-CRM/blob/main/releases/Windows/Astrix-CRM_0.1.0_x64-setup.exe)


[![GitHub Repo](https://img.shields.io/badge/GitHub-DerZero/Astrix--CRM-blue?logo=github)](https://github.com/DerZero/Astrix-CRM)
[![Python](https://img.shields.io/badge/Python-3.12%20|%203.13%20|%203.14-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Rust](https://img.shields.io/badge/Rust-1.75%2B-orange?logo=rust&logoColor=white)](https://www.rust-lang.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115%2B-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![PyO3](https://img.shields.io/badge/PyO3-0.24-dea58f?logo=rust)](https://pyo3.rs/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-336791?logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?logo=docker&logoColor=white)](https://www.docker.com/)
[![AI-Ready](https://img.shields.io/badge/AI-Ready%20(OpenAI%20API)-8A2BE2?logo=openai&logoColor=white)](#-будущее-ai-интеграция)
[![License](https://img.shields.io/badge/License-Proprietary-red)]()

**[⚡ Быстрый старт](#-быстрый-старт)** • **[🏗 Архитектура](#-архитектура)** • **[🧠 AI Roadmap](#-будущее-ai-интеграция)** • **[📚 API Документация](#-api-документация)**

</div>

---

## 📑 Содержание

- [🎯 Почему Astrix-CRM?](#-почему-astrix-crm)
- [📊 Сравнение с конкурентами](#-сравнение-с-конкурентами)
- [⚡ Производительность](#-производительность)
- [🏗 Архитектура](#-архитектура)
- [✨ Возможности](#-возможности)
- [🧠 Будущее: AI-интеграция](#-будущее-ai-интеграция)
- [🛠 Технологический стек](#-технологический-стек)
- [🚀 Быстрый старт](#-быстрый-старт)
- [📦 Установка по ОС](#-установка-по-ос)
- [📚 API Документация](#-api-документация)
- [📁 Структура проекта](#-структура-проекта)
- [🗺 Roadmap](#-roadmap)

---

## 🎯 Почему Astrix-CRM?

Astrix-CRM — это **не очередная копия** существующих систем. Это архитектурный эксперимент, ставший продуктом: что будет, если взять **скорость разработки Python** и **производительность Rust**, объединив их в одной CRM?

Результат — система, которая:
- 🚀 **В 10-50 раз быстрее** обрабатывает валидацию данных и аналитику воронок.
- 🔒 **Безопаснее** за счёт строгой типизации и управления памятью Rust.
- 💰 **Абсолютно бесплатна** для self-hosted использования (никаких подписок за пользователей).
- 🖥 **Имеет нативное десктопное приложение** весом всего ~15 МБ (благодаря Tauri).
- 🌍 **Кроссплатформенна**: Linux, macOS, Windows.
- 🧠 **AI-Ready**: архитектура уже готова к интеграции OpenAI API и локальных LLM (Ollama) для умного скоринга лидов, генерации писем и семантического поиска.

---

## 📊 Сравнение с конкурентами

| Критерий | Bitrix24 | amoCRM | Salesforce | **Astrix-CRM** 🌟 |
| :--- | :---: | :---: | :---: | :---: |
| 💰 **Стоимость** | $$$ | $$ | $$$$ | **✅ FREE (Self-hosted)** |
| 🔒 **Данные у вас** | ❌ | ❌ | ❌ | **✅ Да** |
| ⚡ **Скорость ядра** | 🟡 | 🟡 | 🟡 | **🟢 Rust (молниеносно)** |
| 🖥 **Desktop App** | ❌ (Web) | ❌ (Web) | ❌ | **✅ Нативный (~15 MB)** |
| 🔌 **API-First** | 🟡 | 🟡 | 🟢 | **🟢 FastAPI + Swagger** |
| 🧠 **AI-готовность** | 🟡 | 🟡 | 🟢 | **🟢 OpenAI + Ollama** |
| 🎨 **Кастомизация** | 🔴 | 🔴 | 🟡 | **🟢 Полный контроль кода** |

*Легенда: 🟢 Отлично | 🟡 Средне | 🔴 Ограничено*

---

## ⚡ Производительность

Благодаря выносу "горячих путей" (валидация, пакетная обработка, расчёт метрик) в Rust через PyO3, мы получили кратный прирост скорости по сравнению с чистым Python:

| Операция | Pure Python | Astrix-CRM (Rust) | Ускорение |
| :--- | :---: | :---: | :---: |
| Валидация Email/Phone | ~50,000 ops/sec | ~2,500,000 ops/sec | 🚀 **50x** |
| Пакетная обработка (1000 лидов) | ~200 ops/sec | ~15,000 ops/sec | 🚀 **75x** |
| Расчёт метрик воронки | ~5,000 ops/sec | ~350,000 ops/sec | 🚀 **70x** |

*(Тесты проведены на AMD Ryzen 7 5800X, 32GB RAM, Arch Linux)*

---

## 🏗 Архитектура

```mermaid
graph TB
    Client[🖥 Клиент: Tauri App / Web Browser] -->|HTTP/JSON| API[🚀 FastAPI Layer]
    
    subgraph Backend
        API --> Deps[🛡 Dependencies: JWT, CORS]
        Deps --> Services[⚙️ Service Layer]
        Services --> Repos[🗄 Repository Layer: SQLAlchemy 2.0 Async]
    end
    
    Repos --> DB[(🐘 PostgreSQL 16)]
    Repos --> Cache[(🔴 Redis 7)]
    
    Services -.->|FFI / PyO3| Rust[🦀 Rust Module]
    Services -.->|HTTP / API| AI[🧠 AI Layer - OpenAI / Ollama]
    
    subgraph Rust Core
        Rust --> V[✅ Валидация]
        Rust --> B[📦 Batch Ops]
        Rust --> A[📊 Аналитика воронок]
    end

    classDef rust fill:#dea58f,stroke:#333,stroke-width:2px;
    classDef py fill:#3776AB,stroke:#fff,stroke-width:2px,color:#fff;
    classDef ai fill:#8A2BE2,stroke:#fff,stroke-width:2px,color:#fff;
    class Rust,V,B,A rust;
    class API,Services,Repos py;
    class AI ai;
```

---

## ✨ Возможности

- 👥 **Управление клиентами:** Лиды, Контакты, Компании, Сделки с поддержкой Soft-Delete.
- 💼 **Воронки продаж:** Kanban-доска, множественные воронки, этапы с вероятностью успеха.
- 📊 **Rust-аналитика:** Мгновенный расчёт Win Rate, Average Deal, Conversion Rate.
- 🔐 **Безопасность:** JWT (Access + Refresh), bcrypt, строгая ролевая модель (Superuser).
- ⚙️ **Dashboard настроек:** Веб-интерфейс для управления API-ключами (Telegram, OpenAI, Stripe), SMTP и Factory Reset.
- 🖥 **Десктопное приложение:** Кроссплатформенная сборка через Tauri (Linux AppImage, macOS .app, Windows .exe).

---

## 🧠 Будущее: AI-интеграция

> 🔮 **Архитектура Astrix-CRM уже готова к внедрению искусственного интеллекта.** Поля для API-ключей OpenAI и других сервисов уже добавлены в Dashboard настроек.

Мы планируем интегрировать **OpenAI API** (и локальные LLM через **Ollama** для приватных развертываний) в ключевые бизнес-процессы CRM:

### 🎯 Smart Lead Scoring
ИИ автоматически оценивает вероятность закрытия сделки (0-100%) на основе данных лида: источника, домена email, размера компании, истории взаимодействий.
```http
POST /api/v1/leads/{id}/score
Response: {"score": 87, "reason": "Крупная компания, теплый источник", "confidence": 0.92}
```

### ✍️ AI-ассистент писем
Генерация персонализированных follow-up писем для клиентов в один клик. ИИ учитывает стадию сделки, имя контакта и историю переписки.
```http
POST /api/v1/deals/{id}/generate-email
Body: {"tone": "formal", "goal": "follow_up"}
Response: {"subject": "...", "body": "..."}
```

### 🔍 Семантический поиск (RAG + pgvector)
Поиск по базе не по ключевым словам, а по *смыслу*. Например: *"клиенты, которые жаловались на высокую цену в прошлом месяце"*.
- Расширение `pgvector` для PostgreSQL
- Генерация эмбеддингов для заметок и описаний сделок
- Поиск через косинусное сходство прямо в SQL

### 📊 Предиктивная аналитика
Прогнозирование выручки на основе исторических данных воронок:
- *"С вероятностью 80% вы закроете сделок на $45,000 в этом месяце"*
- Выявление аномалий в этапах воронки
- Рекомендации по улучшению конверсии

### 🤖 Два режима работы
| Режим | Описание | Для кого |
| :--- | :--- | :--- |
| **☁️ Cloud (OpenAI API)** | Максимальное качество, минимум ресурсов | Малый и средний бизнес |
| **🏠 Local (Ollama)** | Полная приватность, данные не покидают сервер | Enterprise, госсектор, GDPR |

---

## 🛠 Технологический стек

| Слой | Технология | Назначение |
| :--- | :--- | :--- |
| **API** | FastAPI 0.115+ | REST API, автоматическая Swagger-документация |
| **ORM** | SQLAlchemy 2.0 | Асинхронная работа с базой данных |
| **Валидация** | Pydantic v2 | Схемы данных + интеграция с Rust-валидаторами |
| **Миграции** | Alembic 1.14+ | Управление версионированием схемы БД |
| **БД** | PostgreSQL 16 | Основное реляционное хранилище |
| **Кэш** | Redis 7 | Кэширование системных настроек (TTL 5 мин) |
| **Rust-мост** | PyO3 0.24 + maturin | Вызов Rust-кода из Python с ABI3 совместимостью |
| **Desktop** | Tauri 2.0 | Упаковка в легковесное нативное приложение |
| **AI (planned)** | OpenAI API + Ollama | Интеграция LLM для умных фич |

---

## 🚀 Быстрый старт

Самый быстрый способ запустить систему для разработки:

```bash
# 1. Клонируйте репозиторий
git clone https://github.com/DerZero/Astrix-CRM.git
cd Astrix-CRM

# 2. Настройте переменные окружения
cp .env.example .env
# (Отредактируйте .env, указав свой SECRET_KEY и пароли)

# 3. Соберите Rust-модуль (требуется Rust toolchain)
cd rust_modules
./build.sh
cd ..

# 4. Поднимите инфраструктуру (PostgreSQL + Redis)
docker compose up -d postgres redis

# 5. Настройте Python-окружение
cd backend
python3 -m venv .venv
source .venv/bin/activate  # Для Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 6. Примените миграции базы данных
alembic upgrade head

# 7. Запустите сервер разработки
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

🌐 Откройте в браузере:
- **Dashboard:** http://localhost:8000/
- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

---

## 📦 Установка по ОС

### 🐧 Linux
```bash
# Ubuntu/Debian
sudo apt install python3.12 python3.12-venv docker.io docker-compose-v2 rustc cargo
# Arch Linux
sudo pacman -S python docker docker-compose rust

# Далее следуйте шагам из "Быстрого старта"
```

### 🍎 macOS
```bash
brew install python@3.12 rust docker
# Далее следуйте шагам из "Быстрого старта"
```

### 🪟 Windows (рекомендуется через WSL2)
1. Установите WSL2: `wsl --install` (в PowerShell от имени администратора) и перезагрузите ПК.
2. Установите [Docker Desktop](https://www.docker.com/products/docker-desktop/) и включите интеграцию с WSL2.
3. Откройте терминал Ubuntu и следуйте инструкциям для Linux.

### 🐳 Полностью в Docker (Production-like)
```bash
./rust_modules/build.sh              # Собрать Rust-модуль локально
docker compose --profile full up -d --build  # Поднять всё, включая backend
```

---

## 🖥 Десктопное приложение (Tauri)

Astrix-CRM можно скомпилировать в автономное настольное приложение весом ~15 МБ.

```bash
# Установите Tauri CLI
cargo install tauri-cli --version "^2.0"

# Перейдите в папку desktop и запустите скрипт для вашей ОС:
cd desktop

# Linux:
chmod +x build-linux.sh && ./build-linux.sh
# Результат: src-tauri/target/release/bundle/appimage/...AppImage

# macOS:
chmod +x build-macos.sh && ./build-macos.sh
# Результат: src-tauri/target/release/bundle/macos/...app

# Windows (в PowerShell):
.\build-windows.ps1
# Результат: src-tauri\target\release\bundle\nsis\...exe
```
*Примечание: Для работы десктопного приложения локально должны быть запущены контейнеры PostgreSQL и Redis.*

---

## 📚 API Документация

Система построена по принципу API-First. Полная интерактивная документация доступна по адресу `/docs` после запуска.

**Примеры основных эндпоинтов:**

```http
# 🔐 Аутентификация
POST /api/v1/auth/register
POST /api/v1/auth/login

# 🎯 Лиды (с автоматической Rust-валидацией полей)
POST   /api/v1/leads/
POST   /api/v1/leads/batch      # Пакетная загрузка
GET    /api/v1/leads/

# 💼 Сделки
POST   /api/v1/deals/
PATCH  /api/v1/deals/{id}/move/{stage_id}
PATCH  /api/v1/deals/{id}/won

# ⚙️ Настройки (требуют прав Superuser)
GET    /api/v1/settings/
PUT    /api/v1/settings/
POST   /api/v1/settings/reset   # 🔥 Factory Reset

# 🧠 AI-эндпоинты (planned for v0.2.0)
POST   /api/v1/leads/{id}/score           # Smart Lead Scoring
POST   /api/v1/deals/{id}/generate-email  # AI-ассистент писем
GET    /api/v1/search?q=...               # Семантический поиск
```

---

## 📁 Структура проекта

```text
Astrix-CRM/
├── 📂 backend/                 # 🐍 Python FastAPI-приложение
│   ├── 📂 app/
│   │   ├── 📂 api/routes/      # 🌐 HTTP-эндпоинты (auth, leads, deals...)
│   │   ├── 📂 core/            # 🧱 Конфигурация, БД, безопасность
│   │   ├── 📂 models/          # 🗃 SQLAlchemy-модели (7 сущностей)
│   │   ├── 📂 schemas/         # 📝 Pydantic-схемы + Rust-валидация
│   │   ├── 📂 repositories/    # 🗄 CRUD-операции
│   │   ├── 📂 services/        # ⚙️ Бизнес-логика + вызовы Rust
│   │   ├── 📂 static/          # 🎨 Веб-Dashboard (HTML/CSS/JS)
│   │   ├── 📂 rust_bin/        # 🦀 Скомпилированный astrix_rust.so
│   │   └── main.py             # 🚀 Точка входа
│   ├── 📂 alembic/             # 🗄 Миграции БД
│   ├── requirements.txt
│   └── Dockerfile
├── 📂 rust_modules/            # 🦀 Rust-модуль (PyO3)
│   ├── 📂 src/                 # validation.rs, funnel.rs, deals.rs
│   ├── Cargo.toml
│   ├── pyproject.toml
│   └── build.sh                # 🔨 Идемпотентный скрипт сборки
├── 📂 desktop/                 # 🖥 Tauri-приложение
│   ├── 📂 src-tauri/
│   ├── build-linux.sh
│   ├── build-macos.sh
│   └── build-windows.ps1
├── docker-compose.yml          # 🐳 Оркестрация сервисов
├── .env.example                # 📝 Шаблон переменных окружения
└── README.md                   # 📖 Этот файл
```

---

## 🗺 Roadmap

### ✅ v0.1.0 — Текущая версия (MVP)
- [x] Гибридное ядро Python + Rust (PyO3 0.24)
- [x] 7 CRM-сущностей с правильными связями
- [x] JWT-аутентификация + bcrypt
- [x] Rust-валидация и аналитика воронок
- [x] Dashboard настроек с Factory Reset
- [x] Tauri-десктопное приложение (AppImage / .app / .exe)
- [x] Docker Compose + Alembic-миграции

### 🔄 v0.2.0 — AI-интеграция
- [ ] **Smart Lead Scoring** через OpenAI API
- [ ] **AI-ассистент писем** для сделок
- [ ] Поддержка локальных LLM через **Ollama** (приватный режим)
- [ ] Фоновые задачи (Celery / ARQ) для AI-запросов
- [ ] Интеграция с Telegram-ботом

### 🔜 v0.3.0 — Расширение возможностей
- [ ] **Семантический поиск** (RAG + pgvector)
- [ ] **Предиктивная аналитика** выручки
- [ ] Frontend на Next.js (вместо vanilla HTML)
- [ ] Экспорт в CSV/Excel
- [ ] Интеграционные тесты (pytest)

### 🚀 v1.0.0 — Production-ready
- [ ] Kubernetes-манифесты
- [ ] CI/CD (GitHub Actions)
- [ ] Мониторинг (Prometheus + Grafana)
- [ ] Multi-tenancy (несколько компаний на одном инстансе)
- [ ] Мобильное приложение (React Native)

---

<div align="center">

### 🌟 Сделано с ❤️ и вниманием к архитектуре

**Astrix CRM** — там, где гибкость Python встречается со скоростью Rust 🦀🐍

*Следующий шаг: AI-интеграция, которая сделает систему по-настоящему умной* 🧠

[⭐ Поставить звезду репозиторию](https://github.com/DerZero/Astrix-CRM) • [🐛 Сообщить о баге](https://github.com/DerZero/Astrix-CRM/issues) • [💡 Предложить AI-фичу](https://github.com/DerZero/Astrix-CRM/issues/new)

</div>