
### 4. `docs/architecture.md`

```markdown
# Архитектура системы оценки компетенций

## Компоненты (состояние на июнь 2025)

### 1. Скриптовый пайплайн (ядро оценки)
- `generate_synthetic_data.py` – создаёт синтетические JSON-файлы
- `collect_data.py` – вычисляет индикаторы (часть через LLM)
- `evaluate.py` – непрерывная оценка (`skill_score`)
- `generate_report.py` – Markdown-отчёт
- `llm_client.py` – интеграция с OpenRouter

### 2. Бэкенд (FastAPI + PostgreSQL)
- 9 REST эндпоинтов (регистрация, логин, запуск оценки, получение результата, история, динамика, PDF-отчёт, health)
- JWT-аутентификация, роли (admin/user)
- Сохранение истории оценок в БД
- Фоновый запуск оценки (через `subprocess` вызов пайплайна)

### 3. База данных (PostgreSQL)
- 8 таблиц: roles, users, etalon_versions, assessments, assessment_skills, indicator_values, artifacts, audit_log
- JSONB-колонки для гибкого хранения индикаторов, метаданных, результатов

### 4. ИИ-агенты (опционально, `src/agents/`)
- MetricExtractor, TextAnalyzer, ProfilingAgent, MatchingAgent
- Поддерживают режимы rules / llm (через OpenRouter)

## Поток данных (полный цикл)

1. Пользователь → API `POST /assessments/run` (с токеном)
2. Бэкенд запускает `python main.py` с аргументами (период, grade) в фоне
3. Пайплайн генерирует синтетические данные → вычисляет индикаторы → оценку → отчёт
4. Результаты сохраняются в `data/actual_profiles/evaluation_result.json`
5. Бэкенд читает этот JSON и сохраняет в БД (таблицы `assessments`, `assessment_skills`, `indicator_values`)
6. Пользователь получает `assessment_id` и может запросить результат, динамику или PDF-отчёт

## Технологический стек

- **Язык:** Python 3.11
- **Backend-фреймворк:** FastAPI
- **БД:** PostgreSQL + asyncpg, SQLAlchemy 2.0 async
- **Миграции:** Alembic
- **Аутентификация:** JWT (python-jose), bcrypt (passlib)
- **PDF-отчёты:** reportlab
- **Контейнеризация:** Docker, Docker Compose
- **LLM:** OpenRouter (через HTTP-клиент)

## Структура проекта (актуальная)
.
├── backend/
│ ├── app/
│ │ ├── init.py
│ │ ├── main.py
│ │ ├── config.py
│ │ ├── database.py
│ │ ├── models.py
│ │ ├── schemas.py
│ │ ├── auth.py
│ │ ├── routes.py
│ │ ├── assessment_runner.py
│ │ └── utils.py
│ ├── alembic/
│ │ └── versions/
│ │ └── 001_initial_migration.py
│ ├── requirements.txt
│ ├── Dockerfile
│ ├── docker-compose.yml
│ ├── entrypoint.sh
│ ├── .env.example
│ └── alembic.ini
├── src/
│ ├── agents/
│ ├── generate_synthetic_data.py
│ ├── collect_data.py
│ ├── evaluate.py
│ ├── generate_report.py
│ ├── llm_client.py
│ └── utils.py
├── config/
│ └── etalon_prototype.json
├── data/
│ ├── synthetic/
│ └── actual_profiles/
├── main.py
└── docs/

## Перспективы развития

- Замена синтетических данных на интеграцию с реальными API (GitHub, Jira, Slack)
- Полная интеграция агентной архитектуры в основной пайплайн
- Автоматическая загрузка эталона через API
- Веб-интерфейс на React