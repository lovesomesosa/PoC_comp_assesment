# API Спецификация

Базовый URL: `http://localhost:8000`

## Аутентификация

- Все эндпоинты, кроме `/auth/register` и `/auth/login`, требуют JWT токена в заголовке:`Authorization: Bearer <token>`

## Эндпоинты

### 1. `POST /auth/register`

Регистрация нового пользователя.

**Request body:**
```json
{
  "username": "john_doe",
  "email": "john@example.com",
  "password": "secret123",
  "full_name": "John Doe"
}

**Response: 201 Created**
```json
{
  "id": 1,
  "username": "john_doe",
  "email": "john@example.com",
  "full_name": "John Doe",
  "role": "user"
}

### 2. POST /auth/login
**Request body:**

{
  "username": "john_doe",
  "password": "secret123"
}

Response: 200 OK

json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer"
}
GET /auth/me
Возвращает данные текущего пользователя (из токена).

Response: 200 OK

json
{
  "id": 1,
  "username": "john_doe",
  "email": "john@example.com",
  "full_name": "John Doe",
  "role": "user"
}
2. Оценка компетенций
POST /assessments/run
Запускает оценку для текущего пользователя. Период опционален (по умолчанию – последние 30 дней). Запускается в фоне, возвращает assessment_id и статус pending.

Request body:

json
{
  "period_start": "2025-05-01",
  "period_end": "2025-05-31",
  "expected_grade": "Middle"
}
period_start, period_end – даты в формате YYYY-MM-DD (опционально)

expected_grade – Junior, Middle, Senior (опционально, по умолчанию Middle)

Response: 202 Accepted

json
{
  "assessment_id": 42,
  "status": "pending"
}
GET /assessments/{id}
Получить результат выполненной оценки.

Response: 200 OK

json
{
  "id": 42,
  "user_id": 1,
  "period_start": "2025-05-01",
  "period_end": "2025-05-31",
  "overall_score": 66.7,
  "status": "completed",
  "error_message": null,
  "evaluated_at": "2025-06-15T10:00:00Z",
  "skills": {
    "hard_python": {
      "skill_name": "Python",
      "display_name": "Python",
      "skill_score": 0.6667,
      "achieved_level": 2,
      "expected_level": 3,
      "met_expected": 2,
      "total_expected": 3,
      "met_next": 0,
      "status": "below"
    },
    "hard_docker": {
      "skill_name": "Docker",
      "skill_score": 1.0,
      "status": "meets"
    }
  }
}
GET /assessments/user/history
Список оценок текущего пользователя с пагинацией.

Query параметры:

skip (int, по умолч. 0)

limit (int, по умолч. 10)

Response: 200 OK

json
{
  "items": [
    {
      "id": 42,
      "period_start": "2025-05-01",
      "period_end": "2025-05-31",
      "overall_score": 66.7,
      "evaluated_at": "2025-06-15T10:00:00Z"
    },
    {
      "id": 41,
      "period_start": "2025-04-01",
      "period_end": "2025-04-30",
      "overall_score": 61.9,
      "evaluated_at": "2025-05-15T10:00:00Z"
    }
  ],
  "total": 5,
  "skip": 0,
  "limit": 10
}
GET /assessments/user/dynamics
Возвращает временной ряд для построения графиков. Массив объектов, отсортированных по period_end.

Response: 200 OK

json
[
  {
    "period_end": "2025-04-30",
    "overall_score": 61.9,
    "skills": {
      "hard_python": 0.67,
      "hard_docker": 1.0,
      "proc_commit_quality": 0.33
    }
  },
  {
    "period_end": "2025-05-31",
    "overall_score": 66.7,
    "skills": {
      "hard_python": 0.67,
      "hard_docker": 1.0,
      "proc_commit_quality": 0.33
    }
  }
]
3. Отчёты
GET /reports/{assessment_id}/download
Генерирует PDF-отчёт по результатам оценки. Содержит таблицу навыков, индикаторов и цветовую индикацию.

Response: 200 OK – файл application/pdf (скачивается как assessment_report_{id}.pdf)

В случае отсутствия оценки: 404 Not Found

4. Служебные эндпоинты
GET /health
Проверка состояния сервиса и подключения к БД.

Response: 200 OK

json
{
  "status": "ok",
  "db": "connected"
}
При недоступности БД: 503 Service Unavailable

Коды ответов (общие)
Код	Описание
200	Успешный запрос
201	Объект создан
202	Запрос принят в обработку (асинхронная задача)
400	Неверный формат запроса или пропущены обязательные поля
401	Отсутствует или недействительный JWT токен
403	Недостаточно прав (например, попытка административного действия от обычного пользователя)
404	Объект не найден (оценка, пользователь)
422	Ошибка валидации данных (Pydantic)
500	Внутренняя ошибка сервера
Примеры полных запросов (curl)
Регистрация
bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"alice","email":"alice@example.com","password":"secret","full_name":"Alice Smith"}'
Логин
bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"alice","password":"secret"}'
Запуск оценки (с токеном)
bash
TOKEN="eyJhbGciOiJIUzI1NiIs..."
curl -X POST http://localhost:8000/assessments/run \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"period_start":"2025-05-01","period_end":"2025-05-31","expected_grade":"Middle"}'
Получение результата
bash
curl http://localhost:8000/assessments/42 -H "Authorization: Bearer $TOKEN"
Скачать PDF
bash
curl -OJ http://localhost:8000/reports/42/download -H "Authorization: Bearer $TOKEN"
Динамика
bash
curl http://localhost:8000/assessments/user/dynamics -H "Authorization: Bearer $TOKEN"
Health check
bash
curl http://localhost:8000/health
Примечания
Все даты передаются и возвращаются в формате YYYY-MM-DD (без времени).

Оценка выполняется асинхронно. После получения assessment_id можно периодически опрашивать GET /assessments/{id}, пока статус не станет completed или error.

PDF-отчёты генерируются на лету и не сохраняются на диске (только в ответе).

Для административных эндпоинтов (загрузка эталона, управление пользователями) будет добавлена роль admin; они пока не реализованы.