# Бэкенд — Система оценки компетенций ИТ-специалистов

FastAPI-приложение с PostgreSQL. Принимает запросы на запуск оценки, в фоне выполняет прототипный пайплайн, сохраняет результаты в базу данных и генерирует PDF-отчёты.

---

## Содержание

- [Структура проекта](#структура-проекта)
- [Быстрый старт — Docker Compose](#быстрый-старт--docker-compose)
- [Локальный запуск без Docker](#локальный-запуск-без-docker)
- [Переменные окружения](#переменные-окружения)
- [API — справочник эндпоинтов](#api--справочник-эндпоинтов)
- [Примеры запросов (curl)](#примеры-запросов-curl)
- [Схема базы данных](#схема-базы-данных)
- [Как работает пайплайн оценки](#как-работает-пайплайн-оценки)
- [Управление миграциями](#управление-миграциями)
- [Исправленные ошибки](#исправленные-ошибки)

---

## Структура проекта

```
prototype_ v1/              ← корень прототипа (PROJECT_ROOT)
├── main.py                 ← оркестратор пайплайна (запускается subprocess-ом)
├── requirements.txt        ← зависимости прототипа
├── .env                    ← OPENROUTER_API_KEY и др.
├── config/
│   └── etalon_prototype.json
├── data/
│   ├── synthetic/          ← генерируемые синтетические данные
│   └── actual_profiles/
│       ├── employee_profile.json    ← результат сбора индикаторов
│       └── evaluation_result.json  ← итог оценки (читается бэкендом)
├── src/                    ← модули прототипа
└── backend/                ← ВСЁ ниже — это бэкенд
    ├── app/
    │   ├── __init__.py
    │   ├── main.py             # FastAPI-приложение, lifespan, CORS
    │   ├── config.py           # Настройки через pydantic-settings
    │   ├── database.py         # Async SQLAlchemy engine, сессия, Base
    │   ├── models.py           # ORM-модели (8 таблиц)
    │   ├── schemas.py          # Pydantic v2 схемы запросов и ответов
    │   ├── auth.py             # JWT (python-jose) + bcrypt (passlib)
    │   ├── routes.py           # Все 9 эндпоинтов
    │   ├── assessment_runner.py# Запуск пайплайна + сохранение в БД
    │   └── utils.py            # Генерация PDF-отчёта (reportlab)
    ├── alembic/
    │   ├── env.py              # Async-окружение alembic
    │   ├── script.py.mako
    │   └── versions/
    │       └── 001_initial_migration.py  # Создаёт все таблицы, сидирует роли
    ├── alembic.ini
    ├── requirements.txt
    ├── Dockerfile
    ├── docker-compose.yml
    ├── .env.example
    ├── entrypoint.sh
    └── README.md               ← этот файл
```

---

## Быстрый старт — Docker Compose

### 1. Скопируйте `.env.example` и задайте секрет

```bash
cp backend/.env.example backend/.env
```

Откройте `backend/.env` и заполните как минимум:
```env
SECRET_KEY=сюда-длинный-случайный-секрет-минимум-32-символа
OPENROUTER_API_KEY=sk-or-v1-...   # если нужен LLM-режим пайплайна
```

### 2. Запустите из корня проекта

```bash
docker compose -f backend/docker-compose.yml up --build
```

Что произойдёт автоматически:
1. Поднимется **PostgreSQL 15** с healthcheck (volume `postgres_data` для персистентности).
2. Бэкенд-контейнер дождётся готовности БД через `pg_isready` (до 30 попыток × 2 сек).
3. Alembic применит миграцию `001_initial_migration` — создаст все таблицы и сидирует роли `admin`/`user`.
4. Запустится **uvicorn** на порту **8000**.

### 3. Откройте Swagger UI

```
http://localhost:8000/docs
```

### Остановка

```bash
docker compose -f backend/docker-compose.yml down          # остановить
docker compose -f backend/docker-compose.yml down -v       # + удалить данные БД
```

---

## Локальный запуск без Docker

### Требования

- Python **3.11+**
- PostgreSQL **15** (локально или `docker run -e POSTGRES_PASSWORD=postgres -p 5432:5432 postgres:15-alpine`)

### Установка

```bash
cd backend
python -m venv .venv

# Windows
.venv\Scripts\activate
# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
```

> Зависимости прототипа (`../requirements.txt`) тоже нужны, если пайплайн будет запускаться локально:
> ```bash
> pip install -r ../requirements.txt
> ```

### Настройка `.env`

Создайте `backend/.env`:

```env
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/assessment_db
SECRET_KEY=my-local-dev-secret-32-chars-min
PROJECT_ROOT=..
```

`PROJECT_ROOT` — путь к корню прототипа. При запуске uvicorn из папки `backend/` значение `..` укажет на нужную директорию.

### Применение миграций

```bash
cd backend
alembic upgrade head
```

### Запуск

```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

---

## Переменные окружения

| Переменная | По умолчанию | Описание |
|---|---|---|
| `DATABASE_URL` | `postgresql+asyncpg://postgres:postgres@db:5432/assessment_db` | Строка подключения к PostgreSQL (драйвер asyncpg) |
| `SECRET_KEY` | `change-me-...` | **Сменить обязательно.** Секрет подписи JWT-токенов |
| `ALGORITHM` | `HS256` | Алгоритм JWT |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60` | Время жизни токена в минутах |
| `PROJECT_ROOT` | *(путь к `backend/../`)* | Абсолютный путь к корню прототипа — откуда запускается `main.py` |
| `OPENROUTER_API_KEY` | `""` | API-ключ OpenRouter (опционально; если пуст — LLM-шаги пайплайна используют заглушки) |
| `OPENROUTER_MODEL` | `openai/gpt-3.5-turbo` | Модель OpenRouter для LLM-шагов |

> В Docker-контейнере `PROJECT_ROOT` устанавливается в `/app/workspace`, куда смонтирован корень проекта.

---

## API — справочник эндпоинтов

Все защищённые эндпоинты требуют заголовок:
```
Authorization: Bearer <jwt-token>
```

### Аутентификация

| Метод | Путь | Auth | Описание |
|---|---|---|---|
| `POST` | `/auth/register` | нет | Регистрация. Все новые пользователи получают роль `user` (id=2) |
| `POST` | `/auth/login` | нет | Вход по username + password. Возвращает JWT |
| `GET` | `/auth/me` | да | Данные текущего пользователя |

**`POST /auth/register`** — тело запроса:
```json
{
  "username": "ivan",
  "email": "ivan@example.com",
  "password": "secret123",
  "full_name": "Иван Иванов",
  "expected_grade": "Middle"
}
```
`expected_grade` — необязательное, по умолчанию `"Middle"`.

**`POST /auth/login`** — тело запроса:
```json
{ "username": "ivan", "password": "secret123" }
```
Ответ: `{ "access_token": "eyJ...", "token_type": "bearer" }`.

---

### Оценки

| Метод | Путь | Auth | Описание |
|---|---|---|---|
| `POST` | `/assessments/run` | да | Запустить оценку в фоне. Возвращает `assessment_id` немедленно |
| `GET` | `/assessments/{id}` | да | Полный результат оценки по ID (навыки + индикаторы) |
| `GET` | `/assessments/user/history` | да | История оценок текущего пользователя с пагинацией |
| `GET` | `/assessments/user/dynamics` | да | Временной ряд баллов для построения графика |

**`POST /assessments/run`** — тело запроса (все поля необязательные):
```json
{
  "period_start": "2025-05-01T00:00:00Z",
  "period_end":   "2025-05-31T23:59:59Z",
  "expected_grade": "Middle"
}
```
- Если `period_start`/`period_end` не переданы — период = последние 30 дней от текущей даты.
- Если `expected_grade` не передан — берётся из профиля пользователя (`users.expected_grade`).

Ответ:
```json
{
  "assessment_id": 1,
  "status": "pending",
  "message": "Оценка запущена в фоне. Проверьте статус через GET /assessments/{id}."
}
```

**`GET /assessments/user/history`** — параметры запроса:
- `page` (int, ≥1, по умолчанию 1)
- `page_size` (int, 1–100, по умолчанию 10)

**`GET /assessments/user/dynamics`** — возвращает только `completed`-оценки, отсортированные по `evaluated_at`.

---

### Отчёты

| Метод | Путь | Auth | Описание |
|---|---|---|---|
| `GET` | `/reports/{id}/download` | да | Скачать PDF-отчёт по завершённой оценке |

Доступен только для оценок со статусом `completed`. Возвращает файл `assessment_{id}_report.pdf` (Content-Type: `application/pdf`).

---

### Системные

| Метод | Путь | Auth | Описание |
|---|---|---|---|
| `GET` | `/health` | нет | Проверка доступности сервиса и БД |

Ответ при норме: `{ "status": "ok", "db": "ok" }`.

---

## Примеры запросов (curl)

```bash
# 1. Регистрация
curl -s -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"ivan","email":"ivan@example.com","password":"secret123","full_name":"Иван Иванов","expected_grade":"Middle"}'

# 2. Логин → получить токен
TOKEN=$(curl -s -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"ivan","password":"secret123"}' \
  | python -c "import sys,json; print(json.load(sys.stdin)['access_token'])")

# 3. Запуск оценки (период задаётся явно)
curl -s -X POST http://localhost:8000/assessments/run \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"period_start":"2025-05-01T00:00:00Z","period_end":"2025-05-31T23:59:59Z"}'

# 4. Проверить статус оценки (pending → running → completed/failed)
curl -s http://localhost:8000/assessments/1 \
  -H "Authorization: Bearer $TOKEN" | python -m json.tool

# 5. История оценок (страница 1, по 5 штук)
curl -s "http://localhost:8000/assessments/user/history?page=1&page_size=5" \
  -H "Authorization: Bearer $TOKEN" | python -m json.tool

# 6. Динамика баллов
curl -s http://localhost:8000/assessments/user/dynamics \
  -H "Authorization: Bearer $TOKEN" | python -m json.tool

# 7. Скачать PDF
curl -s http://localhost:8000/reports/1/download \
  -H "Authorization: Bearer $TOKEN" \
  -o report.pdf && echo "Сохранено: report.pdf"

# 8. Проверка здоровья
curl -s http://localhost:8000/health
```

---

## Схема базы данных

### `roles`
| Колонка | Тип | Описание |
|---|---|---|
| `id` | integer PK | |
| `name` | varchar(50) UNIQUE | `admin`, `user` |
| `description` | text | |

Предзаполняется миграцией: id=1 → `admin`, id=2 → `user`.

---

### `users`
| Колонка | Тип | Описание |
|---|---|---|
| `id` | integer PK | |
| `username` | varchar(100) UNIQUE | Логин |
| `email` | varchar(255) UNIQUE | |
| `password_hash` | varchar(255) | bcrypt-хэш |
| `full_name` | varchar(255) | |
| `role_id` | integer FK → roles | Всегда 2 при регистрации |
| `expected_grade` | varchar(50) | Junior / Middle / Senior |
| `created_at` | timestamptz | |
| `updated_at` | timestamptz | |

---

### `etalon_versions`
| Колонка | Тип | Описание |
|---|---|---|
| `id` | integer PK | |
| `version` | varchar(100) | Тег версии из `etalon_prototype.json` |
| `meta` | JSONB | Всё из файла эталона, кроме поля `skills` |
| `skills` | JSONB | Словарь навыков из файла эталона |
| `created_at` | timestamptz | |
| `is_active` | boolean | |

Запись создаётся автоматически при первом сохранении результатов оценки. Если запись с таким `version` уже есть — используется существующая.

---

### `assessments`
| Колонка | Тип | Описание |
|---|---|---|
| `id` | integer PK | |
| `user_id` | integer FK → users | |
| `etalon_version_id` | integer FK → etalon_versions | Заполняется после завершения пайплайна |
| `period_start` | timestamptz | Начало оцениваемого периода |
| `period_end` | timestamptz | Конец оцениваемого периода |
| `overall_score` | float | Интегральный балл (0–100, из `evaluation_result.json`) |
| `status` | varchar(50) | `pending` → `running` → `completed` / `failed` |
| `error_message` | text | Заполняется при `failed` (последние 1000–2000 символов stderr) |
| `evaluated_at` | timestamptz | Время оценки из `evaluation_result.json` |
| `created_by` | integer FK → users | Кто инициировал (сейчас всегда сам пользователь) |
| `created_at` | timestamptz | |

---

### `assessment_skills`
| Колонка | Тип | Описание |
|---|---|---|
| `id` | integer PK | |
| `assessment_id` | integer FK → assessments | |
| `skill_id` | varchar(100) | Ключ навыка из JSON (`hard_python`, `proc_commit_quality`, …) |
| `skill_name` | varchar(255) | Техническое имя (`Python`, `commit_quality`, …) |
| `display_name` | varchar(255) | Отображаемое имя |
| `skill_type` | varchar(50) | `hard` / `process` / `soft` |
| `achieved_level` | integer | Фактически достигнутый уровень (сейчас не заполняется пайплайном) |
| `expected_level` | integer | Ожидаемый уровень из эталона |
| `skill_score` | float | Балл навыка (0.0–1.0) |
| `met_expected` | integer | Сколько индикаторов уровня выполнено |
| `total_expected` | integer | Сколько индикаторов уровня всего |
| `met_next` | integer | Сколько индикаторов следующего уровня выполнено |
| `status` | varchar(50) | `meets` / `below` / `above` |

---

### `indicator_values`
| Колонка | Тип | Описание |
|---|---|---|
| `id` | integer PK | |
| `assessment_id` | integer FK → assessments | |
| `indicator_id` | varchar(100) | ID индикатора (`py_has_async`, `CM-M-4`, …) |
| `actual_value` | JSONB | Фактическое значение (любой тип: bool, float, string, null) |
| `met` | boolean | Выполнен ли индикатор |
| `reasoning` | text | Обоснование от LLM (из `employee_profile.json → llm_details`) |
| `evidence_refs` | JSONB | Ссылки на артефакты-доказательства |
| `confidence` | float | Уверенность LLM (0.0–1.0) |
| `data_source` | varchar(100) | `git_ast`, `pr_data`, `hr_interview`, `llm_analysis`, … |

---

### `artifacts`
| Колонка | Тип | Описание |
|---|---|---|
| `id` | integer PK | |
| `assessment_id` | integer FK → assessments | |
| `artifact_type` | varchar(100) | Тип артефакта |
| `external_id` | varchar(255) | Внешний ID (например, PR#158) |
| `content` | text | Содержимое |
| `metadata` | JSONB | |
| `retrieved_at` | timestamptz | |

> Таблица зарезервирована. Пайплайн пока не заполняет её автоматически.

---

### `audit_log`
| Колонка | Тип | Описание |
|---|---|---|
| `id` | integer PK | |
| `user_id` | integer FK → users | |
| `action` | varchar(100) | `register`, `login`, `run_assessment` |
| `entity_type` | varchar(100) | `user`, `assessment` |
| `entity_id` | integer | ID сущности |
| `details` | JSONB | Дополнительные данные (например, `{"grade": "Middle"}`) |
| `ip_address` | varchar(45) | Сейчас не заполняется (зарезервировано) |
| `created_at` | timestamptz | |

---

## Как работает пайплайн оценки

```
POST /assessments/run
        │
        ▼
┌─────────────────────────────────────────────┐
│  1. Создаётся запись Assessment             │
│     status = "pending"                      │
│     period_start / period_end из запроса    │
│     (если не переданы → последние 30 дней)  │
└──────────────────┬──────────────────────────┘
                   │  немедленный ответ ──────► { assessment_id, status: "pending" }
                   │
                   ▼  (FastAPI BackgroundTasks)
┌─────────────────────────────────────────────┐
│  2. assessment_runner.run_pipeline_and_save │
│                                             │
│  2.1 status → "running"                     │
│                                             │
│  2.2 Формирование env-переменных:           │
│       ASSESSMENT_USER_ID                    │
│       ASSESSMENT_GRADE                      │
│       ASSESSMENT_PERIOD_START               │
│       ASSESSMENT_PERIOD_END                 │
│       OPENROUTER_API_KEY (если задан)       │
│                                             │
│  2.3 asyncio.create_subprocess_exec(        │
│        python main.py,                      │
│        cwd = PROJECT_ROOT                   │
│      )                                      │
│                                             │
│  2.4 Ждём завершения (stdout/stderr pipe)   │
│      returncode != 0 → status "failed"      │
│                                             │
│  2.5 Читаем файлы результатов:              │
│       data/actual_profiles/                 │
│         evaluation_result.json             │
│         employee_profile.json              │
│                                             │
│  2.6 _get_or_create_etalon_version()        │
│       читает config/etalon_prototype.json   │
│       ищет EtalonVersion по version-тегу    │
│       или создаёт новую запись              │
│                                             │
│  2.7 _save_results():                       │
│       для каждого skill → AssessmentSkill   │
│       для каждого indicator → IndicatorValue│
│       reasoning/evidence из llm_details     │
│                                             │
│  2.8 status → "completed"                   │
│       overall_score, evaluated_at → из JSON │
└─────────────────────────────────────────────┘
        │
        ▼
GET /assessments/{id}  ──► полный результат
GET /reports/{id}/download ──► PDF
```

### Статусы оценки

| Статус | Когда |
|---|---|
| `pending` | Создана, пайплайн ещё не стартовал |
| `running` | `main.py` запущен, ждём завершения |
| `completed` | Результаты сохранены в БД |
| `failed` | Ошибка пайплайна или парсинга; `error_message` содержит stderr |

---

## Управление миграциями

Все команды выполняются из папки `backend/`:

```bash
# Применить все миграции (включая начальную)
alembic upgrade head

# Откатить последнюю миграцию
alembic downgrade -1

# Показать текущую версию схемы
alembic current

# Показать историю миграций
alembic history --verbose

# Автоматически сгенерировать новую миграцию после изменения models.py
alembic revision --autogenerate -m "описание изменения"
```

---

## Исправленные ошибки

При создании бэкенда были обнаружены и исправлены следующие проблемы:

| # | Файл | Проблема | Исправление |
|---|---|---|---|
| 1 | `Dockerfile` | Устанавливался только `curl`, но `entrypoint.sh` вызывает `pg_isready` из пакета `postgresql-client` — контейнер падал с `command not found` | Добавлен `postgresql-client` в `apt-get install` |
| 2 | `app/routes.py` | Импортирован `StreamingResponse`, нигде не использовался | Удалён неиспользуемый импорт |
| 3 | `app/assessment_runner.py` | Импортирован `Path` из `pathlib`, нигде не использовался | Удалён неиспользуемый импорт |
| 4 | `app/schemas.py` | Импортирован `field_validator` из pydantic, нигде не использовался | Удалён неиспользуемый импорт |
| 5 | `app/models.py` | Импортирован `UniqueConstraint` из sqlalchemy, нигде не использовался (уникальность задана через `unique=True` в Column) | Удалён неиспользуемый импорт |
