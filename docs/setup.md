# Установка и запуск системы

## Требования

- Docker, Docker Compose
- Python 3.11+ (для запуска без Docker)
- OpenRouter API ключ (опционально)

## Запуск с Docker Compose

1. Клонировать репозиторий

2. Скопировать `.env.example` в `.env` и заполнить:
- OPENROUTER_API_KEY=sk-or-...
- OPENROUTER_MODEL=openai/gpt-3.5-turbo
- POSTGRES_USER=competency
- POSTGRES_PASSWORD=competency
- POSTGRES_DB=competency_db

3. Запустить контейнеры из корня проекта:
-docker compose -f backend/docker-compose.yml up --build

4. API будет доступно на http://localhost:8000/docs

## Проверка работоспособности
- Открыть http://localhost:8000/health → {"status": "ok", "db": "connected"}
- Зарегистрировать пользователя: POST /auth/register
- Получить токен: POST /auth/login
- Запустить оценку: POST /assessments/run (требуется токен)
- Получить результат: GET /assessments/{id}
- Скачать PDF-отчёт: GET /reports/{assessment_id}/download

## Запуск без Docker (для разработки)
1. Установить PostgreSQL локально и создать БД.

2. Установить зависимости:
- cd backend
- pip install -r requirements.txt

3. Применить миграции:
- alembic upgrade head

4. Запустить сервер:
- uvicorn app.main:app --reload --port 8000

## Тестовые данные
- Синтетические данные для прототипа генерируются скриптом src/generate_synthetic_data.py. При запуске оценки через API они используются автоматически.

### Переменные окружения
Переменная	Значение по умолчанию	Описание
DATABASE_URL	(обязательно)	asyncpg URL
JWT_SECRET_KEY	(обязательно)	секрет для JWT
JWT_ALGORITHM	HS256	алгоритм
OPENROUTER_API_KEY	-	ключ OpenRouter
OPENROUTER_MODEL	openai/gpt-3.5-turbo	модель
AGENT_MODE	rules	rules / llm