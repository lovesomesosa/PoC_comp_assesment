# Руководство разработчика

## Структура проекта (актуальная)

project/
├── backend/ # FastAPI + БД
│ ├── app/
│ │ ├── init.py
│ │ ├── main.py # FastAPI приложение
│ │ ├── config.py # pydantic-settings
│ │ ├── database.py # async engine, session
│ │ ├── models.py # 8 SQLAlchemy моделей (JSONB)
│ │ ├── schemas.py # Pydantic схемы
│ │ ├── auth.py # JWT, bcrypt
│ │ ├── routes.py # 9 эндпоинтов
│ │ ├── assessment_runner.py # запуск пайплайна, сохранение в БД
│ │ └── utils.py # генерация PDF (reportlab)
│ ├── alembic/versions/001_initial_migration.py
│ ├── requirements.txt
│ ├── Dockerfile
│ ├── docker-compose.yml
│ ├── entrypoint.sh
│ ├── alembic.ini
│ └── .env.example
├── src/ # существующий прототип
│ ├── agents/ # опциональные ИИ-агенты
│ ├── generate_synthetic_data.py
│ ├── collect_data.py
│ ├── evaluate.py
│ ├── generate_report.py
│ ├── llm_client.py
│ └── utils.py
├── config/etalon_prototype.json
├── data/
│ ├── synthetic/ # сгенерированные JSON
│ └── actual_profiles/ # результаты оценки
├── main.py # старый пайплайн
└── docs/ # документация

## Запуск в режиме разработки

### 1. Только база данных (Docker)

```bash
docker compose -f backend/docker-compose.yml up -d db
2. Применить миграции
bash
cd backend
alembic upgrade head
3. Запустить сервер FastAPI
bash
uvicorn app.main:app --reload --port 8000
После этого API доступно на http://localhost:8000/docs

Альтернатива: всё через Docker Compose
bash
docker compose -f backend/docker-compose.yml up --build
Работа с базой данных
Создание новой миграции
Изменить модель в backend/app/models.py

Сгенерировать миграцию:

bash
alembic revision --autogenerate -m "описание изменений"
Применить:

bash
alembic upgrade head
Прямое подключение к PostgreSQL
bash
docker exec -it competency-db psql -U competency -d competency_db
Как добавить новый эндпоинт
Определить Pydantic схему в schemas.py.

Написать функцию в routes.py, используя Depends(get_current_user) для авторизации.

Если нужна фоновая задача, добавить в assessment_runner.py.

Как запустить оценку вручную (без API)
bash
python main.py
После выполнения результаты появятся в data/actual_profiles/evaluation_result.json.

Как изменить эталон
Отредактировать config/etalon_prototype.json.

Перезапустить оценку.

Переменные окружения (.env)
Переменная	Пример	Обязательная
DATABASE_URL	postgresql+asyncpg://competency:competency@db:5432/competency_db	да
JWT_SECRET_KEY	your-secret-key	да
JWT_ALGORITHM	HS256	нет
OPENROUTER_API_KEY	sk-or-...	нет (для LLM)
OPENROUTER_MODEL	openai/gpt-3.5-turbo	нет
AGENT_MODE	rules	нет
Отладка
Логи FastAPI – выводятся в консоль при запуске uvicorn.

Логи пайплайна – перехватываются assessment_runner.py и пишутся в stdout контейнера.

Проверить сохранение в БД – через psql или GET /assessments/{id}.

Типичные проблемы и решения
Проблема	Возможное решение
ModuleNotFoundError: No module named 'src'	Убедиться, что PYTHONPATH включает корень проекта, или использовать sys.path.insert
Ошибка подключения к БД	Проверить DATABASE_URL и что контейнер с postgres запущен (docker ps)
Миграции не применяются	Выполнить alembic current и alembic history
PDF не генерируется	Убедиться, что reportlab установлен, и в utils.py нет ошибок в данных
JWT не валидируется	Проверить JWT_SECRET_KEY в .env
LLM-индикаторы возвращают заглушку	Проверить OPENROUTER_API_KEY и интернет-соединение
Тестирование через командную строку
bash
# Регистрация
http POST localhost:8000/auth/register username=test email=test@example.com password=123 full_name="Test User"

# Логин
http POST localhost:8000/auth/login username=test password=123
# → получите access_token

# Запуск оценки (токен)
export TOKEN=eyJ...
http POST localhost:8000/assessments/run "Authorization: Bearer $TOKEN"

# Получить результат
http GET localhost:8000/assessments/1 "Authorization: Bearer $TOKEN"

# Динамика
http GET "localhost:8000/assessments/user/dynamics" "Authorization: Bearer $TOKEN"

# Скачать PDF
http GET localhost:8000/reports/1/download "Authorization: Bearer $TOKEN"
Планируемые улучшения
Замена синтетических данных на реальные интеграции (GitHub API, Jira API)

Полная интеграция агентной архитектуры в основной пайплайн

Web-интерфейс на React

Загрузка эталона через API (эндпоинт для администратора)