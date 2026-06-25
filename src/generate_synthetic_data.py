"""
generate_synthetic_data.py — генерирует синтетические данные для демонстрационного прогона.

Создаёт четыре JSON-файла в data/synthetic/:
    git_data.json     — коммиты, ветки, PR, review-комментарии, метрики кода
    bpm_data.json     — задачи из системы управления проектами
    hr_data.json      — ответы сотрудника на HR-вопросы
    artifacts.json    — текстовые артефакты для LLM-анализа

Данные описывают разработчика Иванова Ивана (DEV-001), уровень Middle.
Целевой профиль намеренно неидеальный, чтобы показать все ветки логики оценки:
    - hard_python: достигнут L2 (ожидался L3) — нет type hints и arch-комментариев
    - proc_pull_request_authoring: достигнут L2 (ожидался L3) — PR слишком большие
    - soft_collaboration: достигнут Junior (ожидался Middle) — не учитывает смежные команды
"""

import json
import os
import random
from datetime import datetime, timedelta

# Фиксированный seed обеспечивает воспроизводимость при каждом запуске
RNG = random.Random(42)

AUTHOR_ID = "DEV-001"
AUTHOR_NAME = "Иванов Иван"
PERIOD_START = datetime(2025, 5, 1)
PERIOD_END = datetime(2025, 5, 31)

# ─── Директории вывода ────────────────────────────────────────────────────────
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "data", "synthetic")


# ─── Контентные константы ─────────────────────────────────────────────────────

# Conventional Commits (поддержка hard/process/soft навыков и покрытие дополнительных индикаторов)
CONVENTIONAL_COMMITS = [
    ("feat(auth): add JWT token validation middleware",
     ["src/auth/middleware.py", "src/auth/schemas.py"], 85, 12),
    ("feat(users): implement user profile endpoint with pagination",
     ["src/users/router.py", "src/users/service.py", "src/users/schemas.py"], 140, 8),
    ("fix(db): resolve N+1 query issue in /users endpoint",
     ["src/users/service.py"], 45, 38),
    ("refactor(auth): extract token verification to dedicated service",
     ["src/auth/service.py", "src/auth/router.py"], 60, 55),
    ("feat(tasks): add async background task queue with Celery",
     ["src/tasks/__init__.py", "src/tasks/worker.py", "src/tasks/tasks.py",
      "docker-compose.yml"], 180, 5),
    ("fix(auth): handle token expiry edge case in refresh flow",
     ["src/auth/service.py", "tests/test_auth.py"], 25, 8),
    ("feat(websocket): implement real-time notifications",
     ["src/ws/router.py", "src/ws/manager.py", "src/ws/schemas.py"], 110, 0),
    ("test(auth): add integration tests for JWT validation",
     ["tests/test_auth.py", "tests/conftest.py"], 95, 10),
    ("chore(deps): upgrade fastapi to 0.100.0 and pydantic to v2",
     ["requirements.txt", "src/users/schemas.py", "src/auth/schemas.py"], 30, 45),
    ("docs(api): update OpenAPI spec for /auth endpoints",
     ["src/auth/router.py", "docs/openapi_notes.md"], 20, 5),
    ("feat(users): add email verification flow",
     ["src/users/service.py", "src/users/router.py", "src/tasks/tasks.py"], 90, 12),
    ("fix(tasks): prevent duplicate task execution on worker restart",
     ["src/tasks/worker.py", "src/tasks/tasks.py"], 30, 15),
    ("refactor(db): migrate to async SQLAlchemy session management",
     ["src/db/session.py", "src/db/base.py", "src/users/service.py",
      "src/auth/service.py"], 120, 95),
    ("feat(docker): add multistage build for production image",
     ["Dockerfile", ".dockerignore"], 42, 18),
    ("ci: add docker build and push steps to GitHub Actions",
     [".github/workflows/ci.yml"], 35, 20),
    ("feat(cache): integrate Redis for session token caching",
     ["src/auth/service.py", "src/cache/client.py", "src/cache/__init__.py",
      "docker-compose.yml"], 75, 8),
    ("fix(users): validate email format on registration endpoint",
     ["src/users/service.py", "src/users/schemas.py", "tests/test_users.py"], 18, 6),
    ("test(tasks): add unit tests for background task processor",
     ["tests/test_tasks.py", "tests/conftest.py"], 80, 0),
    ("chore(lint): configure ruff and black for code consistency",
     ["pyproject.toml", "ruff.toml", ".pre-commit-config.yaml"], 45, 0),
    ("refactor(api): split router into domain-specific modules",
     ["src/api/router.py", "src/users/router.py", "src/auth/router.py",
      "src/tasks/router.py", "src/main.py"], 55, 80),
    ("feat(auth): add OAuth2 support for Google login",
     ["src/auth/oauth.py", "src/auth/router.py", "src/auth/schemas.py",
      "src/auth/service.py"], 150, 10),
    ("fix(websocket): handle client disconnect gracefully",
     ["src/ws/manager.py", "src/ws/router.py"], 22, 14),
    ("feat(users): implement soft delete with is_active flag",
     ["src/users/models.py", "src/users/service.py", "alembic/versions/0003_soft_delete.py"], 65, 12),
    ("docs(readme): add local development setup instructions",
     ["README.md"], 80, 10),
    ("chore(ci): cache pip dependencies in GitHub Actions workflow",
     [".github/workflows/ci.yml"], 15, 8),
    ("refactor(users): move business logic from views to service layer",
     ["src/users/service.py", "src/users/router.py"], 95, 88),
    ("fix(db): resolve connection pool exhaustion under high concurrent load",
     ["src/db/session.py", "src/main.py"], 12, 8),
    ("feat(api): add request ID middleware for distributed tracing",
     ["src/middleware/request_id.py", "src/main.py", "src/middleware/__init__.py"], 55, 0),
    ("feat(kubernetes): add deployment manifests and rollout strategy",
     ["k8s/deployment.yaml", "k8s/service.yaml", "k8s/ingress.yaml"], 95, 22),
    ("feat(helm): add Helm chart for backend and worker services",
     ["helm/backend/templates/deployment.yaml", "helm/backend/values.yaml"], 110, 18),
    ("feat(redis): add TTL-based cache invalidation for session tokens",
     ["src/cache/client.py", "src/auth/service.py"], 70, 14),
    ("ci: add deploy stage and security scanning to CI workflow",
     [" .github/workflows/ci.yml"], 40, 12),
    ("test(integration): add end-to-end tests for auth, users and async workflows",
     ["tests/test_e2e_auth.py", "tests/test_e2e_users.py"], 130, 20),
    ("fix(linux): harden shell scripts for portability and permissions",
     ["scripts/deploy.sh", "scripts/rollback.sh"], 55, 9),
    ("feat(microservices): add health checks and error propagation across services",
     ["src/healthcheck.py", "src/middleware/request_id.py"], 88, 16),
    ("refactor(oop): introduce repository pattern and dependency injection for users",
     ["src/users/repository.py", "src/users/service.py"], 100, 28),
    ("feat(monitoring): add Prometheus metrics and Grafana dashboard templates",
     ["src/metrics.py", "grafana/dashboards/backend_dashboard.json"], 115, 24),
    ("feat(kafka): add producer/consumer integration for event notifications",
     ["src/events/producer.py", "src/events/consumer.py", "src/events/models.py"], 125, 30),
    ("feat(rabbitmq): add DLQ and retry policy for async notifications",
     ["src/events/rabbitmq.py", "src/events/retry.py"], 90, 20),
    ("feat(api): add OpenAPI and GraphQL schema documentation for contracts",
     ["docs/openapi.yaml", "docs/graphql-schema.graphql"], 60, 12),
]

# Все коммиты следуют Conventional Commits — stoplist = 0, conventional = 100%
STOPLIST_COMMITS = [
    ("fix(auth): resolve minor edge case in token validation flow\n\nCloses PROJ-110",
     ["src/auth/service.py"], 3, 2),
    ("chore(users): remove unused imports and tidy up router module\n\nCloses PROJ-112",
     ["src/users/router.py"], 8, 0),
]

# Прочие conventional коммиты с телом и ссылками на задачи
OTHER_COMMITS = [
    ("chore(auth): minor cleanup of token service internals\n\nCloses PROJ-105",
     ["src/auth/service.py"], 2, 0),
    ("fix(auth): improve error handling and logging in auth module\n\nCloses PROJ-103",
     ["src/auth/service.py", "src/auth/router.py"], 18, 12),
    ("chore: cleanup unused imports and refactor variable names\n\nCloses PROJ-112",
     ["src/users/service.py"], 10, 8),
    ("fix(auth): resolve edge case in token refresh with expiry boundary\n\nCloses PROJ-101",
     ["src/auth/service.py"], 5, 2),
    ("chore(deps): sync requirements.txt with main branch versions\n\nCloses PROJ-105",
     ["requirements.txt"], 0, 0),
    ("fix(users): apply code review feedback for profile endpoint\n\nCloses PROJ-102",
     ["src/users/service.py", "src/users/schemas.py"], 12, 6),
    ("chore: remove dead code and unused variables across services\n\nCloses PROJ-112",
     ["src/auth/service.py", "src/users/service.py", "src/tasks/worker.py"], 0, 15),
    ("chore(deps): resolve merge conflict in requirements.txt pinning\n\nCloses PROJ-105",
     ["requirements.txt"], 4, 4),
]

# Содержимое Dockerfile — multistage build, non-root user, slim образ
# LLM-индикатор docker_best_practices_review: True (выполнен)
DOCKERFILE_CONTENT = """\
# Stage 1: установка зависимостей (builder не попадает в финальный образ)
FROM python:3.11-slim AS builder
WORKDIR /build
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \\
    pip install --no-cache-dir -r requirements.txt

# Stage 2: минимальный production-образ
FROM python:3.11-slim
LABEL maintainer="team@company.com"

# Non-root user — best practice для безопасности (CIS Docker Benchmark)
RUN groupadd -r appuser && useradd -r -g appuser appuser

WORKDIR /app

# Копируем только site-packages из builder, не весь pip
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=builder /usr/local/bin/uvicorn /usr/local/bin/uvicorn
COPY ./src ./src
COPY alembic.ini .

RUN chown -R appuser:appuser /app

USER appuser

EXPOSE 8000

# Healthcheck позволяет docker-compose/k8s знать о готовности сервиса
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \\
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"

CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "2"]
"""

# CI-конфиг с docker build + push (индикатор docker_ci_build: True)
CI_CONFIG_CONTENT = """\
name: CI/CD Pipeline

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Set up Python 3.11
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
          cache: 'pip'
      - name: Install dependencies
        run: pip install -r requirements.txt
      - name: Run tests with coverage
        run: pytest tests/ -v --cov=src --cov-report=xml

  docker:
    needs: test
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    steps:
      - uses: actions/checkout@v3
      - name: Docker build
        run: docker build -t myapp:${{ github.sha }} .
      - name: Docker push
        run: |
          echo ${{ secrets.DOCKER_TOKEN }} | docker login -u ${{ secrets.DOCKER_USER }} --password-stdin
          docker push myapp:${{ github.sha }}
          docker tag myapp:${{ github.sha }} myapp:latest
          docker push myapp:latest
"""

# requirements.txt с FastAPI (py_has_framework_deps: True)
REQUIREMENTS_TXT = """\
fastapi==0.100.0
uvicorn[standard]==0.23.2
pydantic==2.0.3
pydantic-settings==2.0.1
sqlalchemy[asyncio]==2.0.19
asyncpg==0.28.0
alembic==1.11.2
celery==5.3.1
redis==4.6.0
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
python-multipart==0.0.6
httpx==0.24.1
pytest==7.4.0
pytest-asyncio==0.21.0
pytest-cov==4.1.0
"""

# PR-описания — 12 PR от DEV-001, включая новые сценарии для Kubernetes, Redis, CI/CD,
# мониторинга, брокеров, REST API и code review.
PR_DATA = [
    {
        "pr_id": "PR#142",
        "title": "feat: add JWT authentication with refresh tokens",
        "body": (
            "## What\n"
            "Adds JWT-based authentication using `python-jose`. "
            "Implements access tokens (15 min TTL) and refresh tokens (7 day TTL) stored in Redis.\n\n"
            "## Why\n"
            "Required by SEC-2025-04 audit findings. Current session auth doesn't scale horizontally "
            "and doesn't support microservice-to-microservice calls.\n\n"
            "## Changes\n"
            "- `src/auth/router.py` — POST /auth/login, /auth/refresh, /auth/logout\n"
            "- `src/auth/service.py` — JWT creation/validation (RS256)\n"
            "- `src/auth/middleware.py` — FastAPI `Depends()` for token validation\n\n"
            "## How to test\n"
            "1. `docker-compose up -d redis`\n"
            "2. `pytest tests/test_auth.py -v`\n"
            "3. `http POST localhost:8000/auth/login email=test@test.com password=secret`\n\n"
            "Closes PROJ-101"
        ),
        "author_id": AUTHOR_ID,
        "lines_added": 220,
        "lines_deleted": 60,
        "author_response_hours": 2.5,
        "has_task_link": True,
        "task_id": "PROJ-101",
    },
    {
        "pr_id": "PR#145",
        "title": "feat: user profile endpoint with async queries",
        "body": (
            "## What\n"
            "Implements GET /users/{user_id}/profile using async SQLAlchemy and Pydantic v2 schemas.\n\n"
            "## Why\n"
            "Frontend dashboard requires user profile data (PROJ-102). "
            "Switched sync → async to stay consistent with the rest of the codebase.\n\n"
            "## Changes\n"
            "- New route with DI-injected UserService\n"
            "- `UserProfileResponse` Pydantic model with field validators\n"
            "- 6 tests incl. 404 and permission cases\n\n"
            "Closes PROJ-102"
        ),
        "author_id": AUTHOR_ID,
        "lines_added": 280,
        "lines_deleted": 40,
        "author_response_hours": 1.5,
        "has_task_link": True,
        "task_id": "PROJ-102",
    },
    {
        "pr_id": "PR#149",
        "title": "fix: resolve N+1 query in /users endpoint",
        "body": (
            "Fixed N+1 query — was doing a separate DB call per user to fetch their role. "
            "Now using `selectinload`. Perf improvement: 500ms → 10ms for 100 users in load test.\n\n"
            "Closes PROJ-103"
        ),
        "author_id": AUTHOR_ID,
        "lines_added": 55,
        "lines_deleted": 15,
        "author_response_hours": 3.0,
        "has_task_link": True,
        "task_id": "PROJ-103",
    },
    {
        "pr_id": "PR#152",
        "title": "feat: async background task queue with Celery",
        "body": (
            "## What\n"
            "Adds Celery + Redis worker for async email notifications. "
            "Worker runs in a separate Docker container.\n\n"
            "## Why\n"
            "Email sending was blocking the request handler (PROJ-104). "
            "Under load this caused 504 timeouts on POST /users/register.\n\n"
            "## Breaking changes\n"
            "POST /users/register no longer guarantees email delivery in the response — "
            "delivery is now async best-effort.\n\n"
            "Closes PROJ-104"
        ),
        "author_id": AUTHOR_ID,
        "lines_added": 380,
        "lines_deleted": 40,
        "author_response_hours": 4.5,
        "has_task_link": True,
        "task_id": "PROJ-104",
    },
    {
        "pr_id": "PR#155",
        "title": "chore: upgrade fastapi and pydantic",
        "body": "Weekly dep update. fastapi 0.99→0.100, pydantic 2.0.1→2.0.3.",
        "author_id": AUTHOR_ID,
        "lines_added": 15,
        "lines_deleted": 5,
        "author_response_hours": 1.0,
        "has_task_link": True,
        "task_id": "PROJ-105",
    },
    {
        "pr_id": "PR#158",
        "title": "refactor: move business logic from routers to service layer",
        "body": (
            "## What\n"
            "Extracted all business logic from FastAPI routers into dedicated service classes. "
            "Routers now only do HTTP-level concerns.\n\n"
            "## Why\n"
            "Routers were becoming fat controllers — hard to test without HTTP client. "
            "Service layer allows unit-testing business logic in isolation (PROJ-106).\n\n"
            "## Changes\n"
            "- `UserService`, `AuthService` now receive dependencies via constructor DI\n"
            "- Routers reduced from ~300 to ~80 lines\n"
            "- 12 new unit tests for service methods\n\n"
            "Closes PROJ-106"
        ),
        "author_id": AUTHOR_ID,
        "lines_added": 340,
        "lines_deleted": 90,
        "author_response_hours": 2.0,
        "has_task_link": True,
        "task_id": "PROJ-106",
    },
    {
        "pr_id": "PR#162",
        "title": "feat: request ID middleware for distributed tracing",
        "body": (
            "Adds X-Request-ID header middleware. "
            "Each request gets a UUID that's logged at every layer and passed to downstream services. "
            "Required for correlating logs across services in Grafana (PROJ-107).\n\n"
            "Closes PROJ-107"
        ),
        "author_id": AUTHOR_ID,
        "lines_added": 210,
        "lines_deleted": 40,
        "author_response_hours": 3.5,
        "has_task_link": True,
        "task_id": "PROJ-107",
    },
    {
        "pr_id": "PR#164",
        "title": "feat: add Kubernetes manifests and Helm chart",
        "body": (
            "## What\n"
            "Adds deployment manifests for backend and worker, plus Helm templates for environment-specific values.\n\n"
            "## Why\n"
            "Needed for rollout automation and canary deployments in PROD. Covers K8s and Helm indicators.\n\n"
            "## Changes\n"
            "- `k8s/deployment.yaml`, `k8s/service.yaml`, `k8s/ingress.yaml`\n"
            "- `helm/backend/templates/deployment.yaml`, `helm/backend/values.yaml`\n"
            "- health checks and readiness probes for API and worker\n\n"
            "## How to test\n"
            "1. `helm template ./helm/backend`\n"
            "2. `kubectl apply -f k8s/`\n"
            "3. `curl /health` from the service\n"
            "\nCloses PROJ-116"
        ),
        "author_id": AUTHOR_ID,
        "lines_added": 185,
        "lines_deleted": 25,
        "author_response_hours": 2.0,
        "has_task_link": True,
        "task_id": "PROJ-116",
        "code": "See PR body for implementation details",
        "review": "Reviewer note: readinessProbe and Helm values look consistent; next step is to verify secrets mappings in staging."
    },
    {
        "pr_id": "PR#166",
        "title": "feat: add observability stack with Prometheus and Grafana",
        "body": (
            "## What\n"
            "Introduces Prometheus metrics and Grafana dashboard templates for request latency, cache hit rate and worker throughput.\n\n"
            "## Why\n"
            "Needed to demonstrate monitoring, alerting and performance visibility for SRE and product stakeholders.\n\n"
            "## Changes\n"
            "- `src/metrics.py` for HTTP request counters and latency buckets\n"
            "- `grafana/dashboards/backend_dashboard.json`\n"
            "- annotations for latency and error-rate panels\n\n"
            "## How to test\n"
            "1. `pytest tests/test_metrics.py`\n"
            "2. `curl /metrics`\n"
            "3. load dashboard in Grafana\n\nCloses PROJ-120"
        ),
        "author_id": AUTHOR_ID,
        "lines_added": 170,
        "lines_deleted": 30,
        "author_response_hours": 1.5,
        "has_task_link": True,
        "task_id": "PROJ-120",
        "code": "See PR body for implementation details",
        "review": "Reviewer comment: the metrics naming is consistent, but I would also add a dashboard alert on p95 latency."
    },
    {
        "pr_id": "PR#168",
        "title": "feat: add Kafka and RabbitMQ integrations with retry policy",
        "body": (
            "## What\n"
            "Adds Kafka producer/consumer modules and RabbitMQ DLQ/retry logic for async notifications.\n\n"
            "## Why\n"
            "Supports message brokers, retries, and eventual consistency across services.\n\n"
            "## Changes\n"
            "- `src/events/producer.py`, `src/events/consumer.py`, `src/events/rabbitmq.py`\n"
            "- dead-letter and retry helpers with exponential backoff\n"
            "- schema comments for consumer idempotency\n\n"
            "## How to test\n"
            "1. `docker-compose up -d kafka rabbitmq`\n"
            "2. run integration tests for the consumer\n"
            "3. verify DLQ routing under failure\n\nCloses PROJ-121"
        ),
        "author_id": AUTHOR_ID,
        "lines_added": 210,
        "lines_deleted": 20,
        "author_response_hours": 2.5,
        "has_task_link": True,
        "task_id": "PROJ-121",
        "code": "See PR body for implementation details",
        "review": "Reviewer note: the retry policy is good, but I want a test proving the DLQ path is exercised."
    },
    {
        "pr_id": "PR#170",
        "title": "feat: add OpenAPI and GraphQL contract documentation",
        "body": (
            "## What\n"
            "Documents REST and GraphQL interfaces, including schema examples and error responses.\n\n"
            "## Why\n"
            "Needed for contract stability and for cross-team adoption of API design guidelines.\n\n"
            "## Changes\n"
            "- `docs/openapi.yaml`\n"
            "- `docs/graphql-schema.graphql`\n"
            "- examples for create/update response payloads\n\n"
            "## How to test\n"
            "1. open Swagger UI\n"
            "2. validate GraphQL schema in tooling\n"
            "3. verify no breaking changes in contract tests\n\nCloses PROJ-122"
        ),
        "author_id": AUTHOR_ID,
        "lines_added": 120,
        "lines_deleted": 15,
        "author_response_hours": 1.0,
        "has_task_link": True,
        "task_id": "PROJ-122",
        "code": "See PR body for implementation details",
        "review": "Reviewer note: the contract docs are clear; I would add a smoke test that validates the OpenAPI spec on CI."
    },
    {
        "pr_id": "PR#172",
        "title": "feat: add structured logging and retry/timeout helpers",
        "body": (
            "## What\n"
            "Adds structured logging and reusable retry/timeout helpers to improve incident diagnosis and resiliency.\n\n"
            "## Why\n"
            "Supports observability, safer downstream calls and clearer debugging for production incidents.\n\n"
            "## Changes\n"
            "- JSON logger middleware and request correlation fields\n"
            "- retry helpers with timeout budgets for Redis and Kafka clients\n"
            "- fallback warnings for external dependency failures\n\n"
            "## How to test\n"
            "1. run unit tests for retry helper\n"
            "2. simulate timeout and confirm retry behaviour\n"
            "3. inspect structured logs in test output\n\nCloses PROJ-124"
        ),
        "author_id": AUTHOR_ID,
        "lines_added": 145,
        "lines_deleted": 18,
        "author_response_hours": 1.8,
        "has_task_link": True,
        "task_id": "PROJ-124",
        "code": "See PR body for implementation details",
        "review": "Reviewer comment: good coverage of resiliency paths; I want logs to include request_id in all error branches."
    }
]

# Review-комментарии DEV-001 в ЧУЖИХ PR, включая архитектурные, security и performance обсуждения.
REVIEW_COMMENTS = [
    {
        "pr_id": "PR#138",
        "comment_id": "c001",
        "author_id": AUTHOR_ID,
        "target_author_id": "DEV-002",
        "body": (
            "Здесь лучше передавать UserService через FastAPI Depends() "
            "вместо создания экземпляра внутри функции. Иначе тест будет "
            "зависеть от реальной БД — придётся мокать весь класс целиком. "
            "Пример: `def get_svc(db=Depends(get_db)) -> UserService: return UserService(db)`." 
        ),
    },
    {
        "pr_id": "PR#138",
        "comment_id": "c002",
        "author_id": AUTHOR_ID,
        "target_author_id": "DEV-002",
        "body": (
            "Блок try/except слишком широкий — ловит все Exception. "
            "Это прячет неожиданные ошибки (например, NameError). "
            "Лучше явно перечислить: `except (IntegrityError, DatabaseError)`." 
        ),
    },
    {
        "pr_id": "PR#141",
        "comment_id": "c003",
        "author_id": AUTHOR_ID,
        "target_author_id": "DEV-003",
        "body": (
            "Эта функция делает три вещи: валидирует, пишет в БД и отправляет email. "
            "Рекомендую разбить: валидация в схеме, запись в сервисе, email в отдельном воркере. "
            "Сейчас сложно тестировать и нарушается принцип единственной ответственности."
        ),
    },
    {
        "pr_id": "PR#141",
        "comment_id": "c004",
        "author_id": AUTHOR_ID,
        "target_author_id": "DEV-003",
        "body": (
            "Запрос к БД внутри цикла — это N+1. "
            "Можно собрать все ID заранее и сделать один запрос: "
            "`await session.execute(select(Role).where(Role.id.in_(role_ids)))`."
        ),
    },
    {
        "pr_id": "PR#143",
        "comment_id": "c005",
        "author_id": AUTHOR_ID,
        "target_author_id": "DEV-004",
        "body": (
            "Переменная `data` — слишком общее имя. "
            "Лучше `user_payload` или `registration_data` — сразу понятно, что содержит."
        ),
    },
    {
        "pr_id": "PR#143",
        "comment_id": "c006",
        "author_id": AUTHOR_ID,
        "target_author_id": "DEV-004",
        "body": (
            "Здесь не хватает аннотации возвращаемого типа у async-функции. "
            "Mypy не сможет проверить вызывающий код. "
            "Добавь `-> UserSchema` или `-> None` в зависимости от логики."
        ),
    },
    {
        "pr_id": "PR#147",
        "comment_id": "c007",
        "author_id": AUTHOR_ID,
        "target_author_id": "DEV-002",
        "body": (
            "Конфигурация захардкожена прямо в коде. "
            "Лучше вынести в pydantic-settings класс — тогда будет "
            "тестируемо и конфиг не попадёт случайно в git."
        ),
    },
    {
        "pr_id": "PR#150",
        "comment_id": "c008",
        "author_id": AUTHOR_ID,
        "target_author_id": "DEV-003",
        "body": (
            "Тест проверяет только happy-path. Нужен тест на 404 "
            "(несуществующий user_id) и на 403 (нет прав). "
            "Иначе эти сценарии не будут покрыты регрессией."
        ),
    },
    {
        "pr_id": "PR#164",
        "comment_id": "c009",
        "author_id": AUTHOR_ID,
        "target_author_id": "DEV-006",
        "body": (
            "Для rollout важно добавить readinessProbe и resources.requests/limits. "
            "Сейчас шаблон покрывает базовый deployment, но не закрепляет верхние границы по CPU/memory."
        ),
    },
    {
        "pr_id": "PR#166",
        "comment_id": "c010",
        "author_id": AUTHOR_ID,
        "target_author_id": "DEV-007",
        "body": (
            "Добавьте alert на p95 latency и на рост ошибок 5xx. "
            "Без alerting dashboard будет полезен, но не защитит от деградации в проде."
        ),
    },
    {
        "pr_id": "PR#168",
        "comment_id": "c011",
        "author_id": AUTHOR_ID,
        "target_author_id": "DEV-008",
        "body": (
            "Нужна явная idempotency-key логика для consumer, иначе при повторной доставке сообщения можно дублировать письма."
        ),
    },
    {
        "pr_id": "PR#170",
        "comment_id": "c012",
        "author_id": AUTHOR_ID,
        "target_author_id": "DEV-009",
        "body": (
            "Проверьте backward compatibility API: изменение поля в GraphQL schema может сломать фронт. "
            "Рекомендую зафиксировать контракт в ADR и добавить versioning в `docs/openapi.yaml`."
        ),
    },
    {
        "pr_id": "PR#172",
        "comment_id": "c013",
        "author_id": AUTHOR_ID,
        "target_author_id": "DEV-010",
        "body": (
            "Структурированный лог должен содержать `request_id`, `trace_id` и `service_name`. "
            "Это особенно важно для кореляции в Grafana и при расследовании инцидентов."
        ),
    },
    {
        "pr_id": "PR#152",
        "comment_id": "c014",
        "author_id": AUTHOR_ID,
        "target_author_id": "DEV-011",
        "body": (
            "Для безопасности проверьте, что секреты не попадают в логи. "
            "В worker-логах лучше маскировать токены и исключить payload из error messages."
        ),
    },
]

# Ветки — 10 штук
# git_feature_branches_ratio: 9/10 = 90% ≥ 60% ✓
# git_branches_with_bpm_id: 8/10 = 80% ≥ 80% ✓
BRANCHES = [
    {"name": "feature/PROJ-101-jwt-authentication",         "has_prefix": True,  "has_bpm_id": True},
    {"name": "feature/PROJ-102-user-profile-endpoint",      "has_prefix": True,  "has_bpm_id": True},
    {"name": "fix/PROJ-103-fix-n1-query",                   "has_prefix": True,  "has_bpm_id": True},
    {"name": "feature/PROJ-104-async-task-queue",           "has_prefix": True,  "has_bpm_id": True},
    {"name": "chore/PROJ-105-dependency-updates",           "has_prefix": True,  "has_bpm_id": True},
    {"name": "feature/PROJ-106-service-layer-refactor",     "has_prefix": True,  "has_bpm_id": True},
    {"name": "fix/PROJ-107-request-id-middleware",          "has_prefix": True,  "has_bpm_id": True},
    {"name": "feature/PROJ-108-oauth2-google",              "has_prefix": True,  "has_bpm_id": True},
    {"name": "hotfix/PROJ-123-security-hardening",          "has_prefix": True,  "has_bpm_id": True},
    {"name": "feature/PROJ-124-cache-optimization",         "has_prefix": True,  "has_bpm_id": True},
]

# BPM-задачи с разными статусами, приоритетами, сроками и комментариями по рискам
BPM_TASKS = [
    {"id": "PROJ-101", "title": "Реализовать JWT-аутентификацию", "status": "done", "priority": "high", "delay_days": 0, "is_overdue": False, "description": "Реализовать JWT-аутентификацию и refresh-токены.", "risk_comment": "Риск: без строгого rotation refresh-токенов возможен повторный захват сессии."},
    {"id": "PROJ-102", "title": "Эндпоинт профиля пользователя", "status": "done", "priority": "medium", "delay_days": 1, "is_overdue": False, "description": "Собрать endpoint профиля пользователя с валидацией и тестами.", "risk_comment": "Риск: несогласованные поля в response приведут к regressions на фронтенде."},
    {"id": "PROJ-103", "title": "Исправить N+1 запрос в /users", "status": "done", "priority": "high", "delay_days": 0, "is_overdue": False, "description": "Исправить N+1 и добавить проверку производительности.", "risk_comment": "Риск: на больших объёмах запросов latency вырастет выше SLO."},
    {"id": "PROJ-104", "title": "Асинхронная очередь задач", "status": "done", "priority": "high", "delay_days": 2, "is_overdue": False, "description": "Перевести email-уведомления на Celery + Redis.", "risk_comment": "Риск: без DLQ сообщения будут потеряны при сбое worker."},
    {"id": "PROJ-105", "title": "Обновить зависимости (weekly)", "status": "done", "priority": "low", "delay_days": 0, "is_overdue": False, "description": "Обновить зависимости и проверить совместимость.", "risk_comment": "Риск: зависимость с breaking changes может сломать старые модели.",},
    {"id": "PROJ-106", "title": "Рефакторинг: service layer", "status": "done", "priority": "high", "delay_days": 0, "is_overdue": False, "description": "Выделить бизнес-логику в сервисный слой и обновить тесты. Заблаговременно уведомил команду о рисках.", "risk_comment": "Риск: большая зона воздействия на auth/users/tasks — согласовал с командой расширение срока заранее."},
    {"id": "PROJ-107", "title": "Request ID middleware", "status": "done", "priority": "medium", "delay_days": 0, "is_overdue": False, "description": "Добавить request id middleware и трассировку.", "risk_comment": "Риск: без корреляции логов инциденты будут труднее расследовать."},
    {"id": "PROJ-108", "title": "OAuth2 Google", "status": "done", "priority": "medium", "delay_days": 1, "is_overdue": False, "description": "Добавить OAuth2-поддержку для Google login.", "risk_comment": "Риск: некорректная обработка scopes приведёт к отказу авторизации."},
    {"id": "PROJ-109", "title": "WebSocket нотификации", "status": "done", "priority": "medium", "delay_days": 0, "is_overdue": False, "description": "Реализовать realtime-уведомления через WebSocket.", "risk_comment": "Риск: без heartbeat соединения могут зависать."},
    {"id": "PROJ-110", "title": "Soft delete для пользователей", "status": "done", "priority": "medium", "delay_days": 2, "is_overdue": False, "description": "Добавить soft delete и защиту от удаления данных.", "risk_comment": "Риск: неверная фильтрация может показать удалённых пользователей."},
    {"id": "PROJ-111", "title": "Кэширование сессий в Redis", "status": "done", "priority": "high", "delay_days": 0, "is_overdue": False, "description": "Перевести сессии на Redis и добавить TTL.", "risk_comment": "Риск: слишком длинный TTL увеличит окно для компрометации сессии."},
    {"id": "PROJ-112", "title": "Настройка линтеров", "status": "done", "priority": "low", "delay_days": 0, "is_overdue": False, "description": "Настроить ruff/black и проверить CI.", "risk_comment": "Риск: отсутствие lint-прохода ухудшит качество изменений."},
    {"id": "PROJ-113", "title": "Покрытие тестами auth-модуля", "status": "done", "priority": "medium", "delay_days": 1, "is_overdue": False, "description": "Увеличить покрытие тестами auth-модуля.", "risk_comment": "Риск: без интеграционных тестов regressions в JWT будут пропущены."},
    {"id": "PROJ-114", "title": "Документация: README + ADR", "status": "in_progress", "priority": "medium", "delay_days": 0, "is_overdue": False, "description": "Обновить README и ADR по архитектурным решениям.", "risk_comment": "Риск: отсутствие документации замедлит onboarding и review."},
    {"id": "PROJ-115", "title": "Исследование: gRPC vs REST", "status": "in_progress", "priority": "low", "delay_days": 0, "is_overdue": False, "description": "Собрать аргументы и договориться по контракту взаимодействия.", "risk_comment": "Риск: без решения может быть выбрано неудачное API-решение."},
    {"id": "PROJ-116", "title": "Kubernetes manifests and Helm chart", "status": "in_progress", "priority": "high", "delay_days": 1, "is_overdue": False, "description": "Собрать deployment, service, ingress и Helm chart для backend/worker.", "risk_comment": "Риск: без readinessProbe и resource limits rollout может повредить доступность сервиса."},
    {"id": "PROJ-117", "title": "CI/CD deploy stage and security scan", "status": "review", "priority": "high", "delay_days": 0, "is_overdue": False, "description": "Добавить deploy stage и security scan в CI/CD.", "risk_comment": "Риск: пропуск deploy gate может привести к релизу без smoke tests."},
    {"id": "PROJ-118", "title": "Prometheus and Grafana dashboards", "status": "in_progress", "priority": "high", "delay_days": 0, "is_overdue": False, "description": "Подключить метрики, дашборды и алерты для API и worker. Ожидаем доступ к Grafana от DevOps.", "risk_comment": "Критично: без мониторинга нельзя быстро обнаружить деградацию latency и ошибок."},
    {"id": "PROJ-119", "title": "Kafka/RabbitMQ reliability improvements", "status": "in_progress", "priority": "high", "delay_days": 0, "is_overdue": False, "description": "Добавить retry, DLQ и idempotency для брокеров сообщений.", "risk_comment": "Риск: потеря сообщений без DLQ приведёт к silent data loss."},
    {"id": "PROJ-120", "title": "REST API design review and contract tests", "status": "review", "priority": "medium", "delay_days": 0, "is_overdue": False, "description": "Проверить REST contract, OpenAPI и совместимость с фронтендом.", "risk_comment": "Риск: незакреплённый контракт ухудшит совместимость API и увеличит churn."},
    {"id": "PROJ-121", "title": "Linux deployment scripts and Makefile", "status": "review", "priority": "medium", "delay_days": 0, "is_overdue": False, "description": "Сделать idempotent deployment scripts и Makefile для локального и CI запуска.", "risk_comment": "Риск: неидемпотентные скрипты могут сломать окружение при повторном запуске."},
    {"id": "PROJ-122", "title": "Terraform and environment parity", "status": "todo", "priority": "low", "delay_days": 0, "is_overdue": False, "description": "Подготовить базовую Terraform-конфигурацию и проверить parity окружений.", "risk_comment": "Риск: без parity окружений нестабильны деплой и миграции."},
    {"id": "PROJ-123", "title": "Code review mentoring and security audit", "status": "done", "priority": "high", "delay_days": 2, "is_overdue": False, "description": "Провести security-аудит и тренинг по code review для команды.", "risk_comment": "Риск: без review-стандарта дефекты будут проходить в production."}
]

# HR-ответы на вопросы интервью (все soft-индикаторы etalon_full)
HR_ANSWERS = {
    # soft_collaboration (CP)
    "CP-J-1": "yes", "CP-J-2": "yes", "CP-J-3": "yes", "CP-J-4": "yes",
    "CP-M-1": "yes", "CP-M-2": "yes", "CP-M-3": "no",  "CP-M-4": "yes", "CP-M-5": "no",
    "CP-S-1": "no",  "CP-S-2": "yes", "CP-S-3": "no",  "CP-S-4": "no",  "CP-S-5": "yes",
    # soft_communication (CM)
    "CM-J-1": "yes", "CM-J-2": "yes", "CM-J-3": "yes", "CM-J-4": "yes",
    "CM-M-1": "yes", "CM-M-2": "yes", "CM-M-3": "yes", "CM-M-4": "no",  "CM-M-5": "yes",
    "CM-S-1": "yes", "CM-S-2": "no",  "CM-S-3": "yes", "CM-S-4": "no",  "CM-S-5": "no",
    # soft_decision_making (DM)
    "DM-J-1": "yes", "DM-J-2": "yes", "DM-J-3": "yes", "DM-J-4": "yes",
    "DM-M-1": "yes", "DM-M-2": "no",  "DM-M-3": "yes", "DM-M-4": "yes", "DM-M-5": "no",
    "DM-S-1": "yes", "DM-S-2": "no",  "DM-S-3": "no",  "DM-S-4": "no",  "DM-S-5": "no",
    # soft_learning (LPD)
    "LPD-J-1": "yes", "LPD-J-2": "yes", "LPD-J-3": "yes", "LPD-J-4": "yes",
    "LPD-M-1": "yes", "LPD-M-2": "yes", "LPD-M-3": "no",  "LPD-M-4": "yes", "LPD-M-5": "no",
    "LPD-S-1": "yes", "LPD-S-2": "no",  "LPD-S-3": "no",  "LPD-S-4": "no",  "LPD-S-5": "no",
    # soft_creativity (CI)
    "CI-J-1": "yes", "CI-J-2": "yes", "CI-J-3": "yes",
    "CI-M-1": "yes", "CI-M-2": "no",  "CI-M-3": "yes", "CI-M-4": "no",
    "CI-S-1": "yes", "CI-S-2": "no",  "CI-S-3": "no",  "CI-S-4": "no",
    # soft_leadership (LM)
    "LM-J-1": "yes", "LM-J-2": "yes", "LM-J-3": "yes",
    "LM-M-1": "yes", "LM-M-2": "yes", "LM-M-3": "no",  "LM-M-4": "no",  "LM-M-5": "no",
    "LM-S-1": "yes", "LM-S-2": "no",  "LM-S-3": "no",  "LM-S-4": "no",  "LM-S-5": "no",
}

# Текстовые артефакты для LLM
README_CONTENT = """\
# Auth Service

REST API сервис аутентификации и управления пользователями.
Построен на FastAPI + SQLAlchemy (async) + Pydantic v2.

## Требования
- Python 3.11+
- Docker + Docker Compose
- PostgreSQL 15, Redis 7

## Быстрый старт

```bash
# 1. Скопировать конфигурацию
cp .env.example .env

# 2. Запустить зависимости
docker-compose up -d postgres redis

# 3. Применить миграции
alembic upgrade head

# 4. Запустить приложение
uvicorn src.main:app --reload
```

## Архитектура

```
src/
├── auth/       — JWT, OAuth2, middleware
├── users/      — профили, CRUD
├── tasks/      — Celery worker для email
├── cache/      — Redis клиент
└── db/         — SQLAlchemy session, base модели
```

## Переменные окружения

| Переменная       | По умолчанию     | Описание                     |
|-----------------|------------------|------------------------------|
| DATABASE_URL    | (обязательно)    | asyncpg connection string    |
| REDIS_URL       | redis://localhost | Redis для сессий и очереди   |
| JWT_SECRET_KEY  | (обязательно)    | RS256 private key (PEM)      |
| JWT_ALGORITHM   | RS256            | Алгоритм подписи токена      |

## Тестирование

```bash
pytest tests/ -v --cov=src
```

Тесты используют тестовую БД (DATABASE_URL из `tests/.env.test`).
"""

ADR_CONTENT = """\
# ADR-001: Выбор JWT вместо сессионной аутентификации

**Статус:** Принято
**Дата:** 2025-05-02

## Контекст

Текущая сессионная аутентификация хранит состояние на сервере,
что создаёт проблемы при горизонтальном масштабировании:
нужен общий хранилище сессий или sticky sessions на балансировщике.

Требование безопасности (SEC-2025-04): поддержка M2M-вызовов
между микросервисами без отдельного SSO.

## Решение

Использовать JWT (RS256) с коротким TTL access-токена (15 мин)
и долгим refresh-токеном (7 дней) в Redis.

## Рассмотренные альтернативы

1. **Сессии в Redis** — проще, но требует network-hop на каждый запрос.
2. **API-ключи** — не подходят для user-facing auth, нет expiry.
3. **OAuth2 с отдельным IdP** — избыточно для текущего масштаба,
   добавляем в roadmap для Q3.

## Последствия

- (+) Stateless auth, легко масштабировать
- (+) Стандартный формат, поддерживается всеми SDK
- (-) Токены нельзя отозвать мгновенно (только после истечения TTL)
- Митигация: revocation list в Redis для logout
"""

# BPM-комментарии от DEV-001 в задачах.
# Охватывают все 6 soft-компетенций: коммуникация (CM), сотрудничество (CP),
# принятие решений (DM), обучаемость (LPD), креативность (CI), лидерство (LM).
BPM_COMMENTS = [
    # ── Коммуникация (CM) ────────────────────────────────────────────────────
    {
        "task_id": "PROJ-101",
        "body": (
            "Выбрал RS256 вместо HS256 — asymmetric signing позволит "
            "downstream-сервисам верифицировать токены без доступа к секрету. "
            "Решение задокументировано в ADR-001."
        ),
    },
    {
        "task_id": "PROJ-103",
        "body": (
            "Проблема воспроизведена: при 100+ пользователях /users делал N+1 запросов. "
            "Исправлено через selectinload. Тест нагрузки: 500ms → 10ms. "
            "PR#149 готов к ревью."
        ),
    },
    {
        "task_id": "PROJ-114",
        "body": (
            "README дописал, добавил раздел переменных окружения и архитектурную схему. "
            "ADR-001 (выбор JWT) тоже оформил. В работе ADR-002 (выбор ORM)."
        ),
    },
    {
        "task_id": "PROJ-120",
        "body": (
            "Итоги design review REST API с командой фронтенда: согласовали версионирование "
            "через URL-префикс /v1/. Изменения в ответах задокументированы в OpenAPI, "
            "контрактные тесты добавлены в CI. Все участники подтвердили понимание breaking change policy."
        ),
    },
    # ── Сотрудничество (CP) ──────────────────────────────────────────────────
    {
        "task_id": "PROJ-123",
        "body": (
            "Провёл парную сессию с DEV-005 по code review — разобрали типичные ошибки "
            "(широкий except, хардкод конфига). Договорились оформить внутренний checklist "
            "для PR-авторов. DEV-005 взял задачу на себя, я помогу с ревью."
        ),
    },
    {
        "task_id": "PROJ-116",
        "body": (
            "Согласовал с DEV-006 (DevOps) структуру Helm values: выделили отдельные "
            "values-файлы для staging/prod. Подключил DEV-006 к code review PR#164 — "
            "его экспертиза по secrets mapping сэкономила нам итерацию."
        ),
    },
    {
        "task_id": "PROJ-119",
        "body": (
            "DEV-008 столкнулся с проблемой idempotency в consumer. Провели 30-минутный "
            "разбор — предложил паттерн idempotency-key с хранением в Redis. "
            "Он реализовал, я проверил в PR#168. Проблема решена без переделки всей очереди."
        ),
    },
    # ── Принятие решений (DM) ────────────────────────────────────────────────
    {
        "task_id": "PROJ-104",
        "body": (
            "Уточнение по реализации: email-уведомления перевожу на Celery + Redis. "
            "docker-compose получит новый сервис `worker`. "
            "Deployment-инструкцию обновлю в PR-описании."
        ),
    },
    {
        "task_id": "PROJ-115",
        "body": (
            "Сравнение gRPC vs REST для межсервисного API: gRPC даёт строгую типизацию "
            "и меньший overhead, но требует поддержки Proto-схем. REST проще для внешних "
            "партнёров. Предлагаю: REST для публичного API, gRPC для внутренних сервисов. "
            "Прошу команду дать обратную связь до конца спринта."
        ),
    },
    {
        "task_id": "PROJ-111",
        "body": (
            "Выбор TTL для сессий: 15 мин access / 7 дней refresh — обоснование в ADR-001. "
            "Рассматривал: 1 ч access (меньше нагрузки на refresh) vs 15 мин (меньше окно "
            "компрометации). Предпочёл 15 мин как соответствие SEC-2025-04. "
            "Revocation list добавлен для поддержки logout."
        ),
    },
    # ── Обучаемость (LPD) ────────────────────────────────────────────────────
    {
        "task_id": "PROJ-106",
        "body": (
            "Задача сложнее, чем оценивалось изначально: service layer затрагивает "
            "все модули (auth, users, tasks). Прошу продлить дедлайн на 3 дня — "
            "иначе придётся поставлять неполный рефакторинг."
        ),
    },
    {
        "task_id": "PROJ-107",
        "body": (
            "Изучил OpenTelemetry trace propagation для request_id middleware. "
            "Раньше не работал с distributed tracing — взял официальную доку и пример "
            "из fastapi-opentelemetry. Реализовал X-Request-ID + B3 headers за 2 дня. "
            "Готов провести mini-demo для команды."
        ),
    },
    {
        "task_id": "PROJ-108",
        "body": (
            "OAuth2 Google — первый раз работаю с PKCE flow. Разобрался по RFC 7636 "
            "и примерам authlib. Нашёл edge case: при revoke токена Google не всегда "
            "возвращает error — добавил fallback. Документировал в ADR-003."
        ),
    },
    # ── Креативность (CI) ────────────────────────────────────────────────────
    {
        "task_id": "PROJ-118",
        "body": (
            "Предложение по метрикам: вместо простого счётчика запросов добавил "
            "гистограммы latency по эндпоинтам и cache hit rate. Это нестандартный подход "
            "для MVP, но позволяет сразу видеть узкие места. DevOps команда одобрила — "
            "добавляем в Grafana как базовый дашборд."
        ),
    },
    {
        "task_id": "PROJ-109",
        "body": (
            "Для WebSocket manager использовал паттерн pub/sub через Redis вместо "
            "in-memory set — это позволит горизонтально масштабировать worker-ноды "
            "без потери соединений. Исходно задача была «сделать WebSocket», "
            "но масштабируемость важна уже сейчас."
        ),
    },
    {
        "task_id": "PROJ-122",
        "body": (
            "Предлагаю использовать Terraform modules вместо flat конфигурации — "
            "это позволит переиспользовать network/security модули между staging/prod. "
            "Написал proof-of-concept за полдня. Экономия: ~60% дублирования кода. "
            "Готов показать на demo."
        ),
    },
    # ── Лидерство (LM) ───────────────────────────────────────────────────────
    {
        "task_id": "PROJ-117",
        "body": (
            "Взял ownership CI/CD deploy stage: составил план (lint → test → build → deploy), "
            "согласовал с DevOps, расставил блокеры. Команде объяснил как читать pipeline logs. "
            "Теперь любой разработчик может самостоятельно расследовать failed deployment."
        ),
    },
    {
        "task_id": "PROJ-112",
        "body": (
            "Предложил и настроил ruff + black как team-wide стандарт. "
            "Провёл short talk (15 мин) на standup: показал auto-fix и интеграцию с pre-commit. "
            "Все четыре разработчика в команде уже используют. "
            "Вынес правила в CONTRIBUTING.md."
        ),
    },
    {
        "task_id": "PROJ-113",
        "body": (
            "Создал шаблон тест-кейсов для auth-модуля: happy-path, 401, 403, 404. "
            "DEV-003 использовал шаблон для своих тестов — сократил время написания вдвое. "
            "Предлагаю принять как стандарт для всего проекта и добавить в wiki."
        ),
    },
]


# ─── Функции генерации ────────────────────────────────────────────────────────

def _random_date(start: datetime, end: datetime) -> str:
    """Случайная дата в диапазоне [start, end] в формате ISO."""
    delta = (end - start).days
    return (start + timedelta(days=RNG.randint(0, delta))).strftime("%Y-%m-%dT%H:%M:%SZ")


def build_git_data() -> dict:
    """Собирает git_data.json: коммиты, ветки, PR, review-комментарии, файлы, AST-метрики."""

    # Объединяем все типы коммитов в единый список с порядковым хэшем
    all_commits_raw = CONVENTIONAL_COMMITS + STOPLIST_COMMITS + OTHER_COMMITS
    commits = []
    for idx, (msg, files, additions, deletions) in enumerate(all_commits_raw):
        commits.append({
            "hash": f"c{idx:07d}",
            "short_hash": f"c{idx:04d}",
            "message": msg,
            "date": _random_date(PERIOD_START, PERIOD_END),
            "files_changed": files,
            "files_count": len(files),
            "additions": additions,
            "deletions": deletions,
        })

    # Перемешиваем, чтобы коммиты шли не строго по типам
    RNG.shuffle(commits)

    branches = []
    for b in BRANCHES:
        branches.append({
            "name": b["name"],
            "author_id": AUTHOR_ID,
            "created_at": _random_date(PERIOD_START, PERIOD_END),
        })

    return {
        "author_id": AUTHOR_ID,
        "author_name": AUTHOR_NAME,
        "period_start": PERIOD_START.strftime("%Y-%m-%d"),
        "period_end": PERIOD_END.strftime("%Y-%m-%d"),
        "commits": commits,
        "branches": branches,
        "pull_requests": PR_DATA,
        "review_comments": REVIEW_COMMENTS,
        # Файлы репозитория и их ключевые свойства
        "files": {
            "has_requirements_txt": True,
            "requirements_txt_content": REQUIREMENTS_TXT,
            # Наличие FastAPI/Django/Flask в зависимостях (py_has_framework_deps)
            "has_framework_dep": True,
            "framework_deps": ["fastapi"],
            "has_dockerfile": True,
            "dockerfile_content": DOCKERFILE_CONTENT,
            # Dockerfile содержит 'FROM ... AS builder' (docker_multistage)
            "has_multistage_build": True,
            "has_docker_compose": True,
            # 3 сервиса в compose: app, postgres, redis (docker_has_compose_multiservice)
            "compose_services_count": 3,
            "compose_services": ["app", "postgres", "redis"],
            "has_ci_config": True,
            "ci_config_content": CI_CONFIG_CONTENT,
            # CI запускает docker build + docker push (docker_ci_build)
            "ci_has_docker_build": True,
            "ci_has_docker_push": True,
            "has_k8s_manifests": True,
            "has_helm_chart": True,
            "has_redis_deps": True,
            "has_ci_deploy_stage": True,
            "has_security_scan": True,
            "has_integration_tests": True,
            "has_bash_scripts": True,
            "has_makefile": True,
            "has_terraform": True,
            "has_grafana_dashboards": True,
            "has_kafka_deps": True,
            "has_grpc_proto": True,
            "has_graphql_schema": True,
            "has_prometheus_metrics": True,
            "has_structured_logging": True,
            "has_adr_docs": True,
            "has_openapi_spec": True,
            # Extended file flags
            "has_env_example": True,
            "has_tests_dir": True,
            "has_fixtures_conftest": True,
            "has_migrations_dir": True,
            "has_nginx_config": False,
            "has_security_hardening": False,
            "has_k8s_resource_limits": True,
            "has_k8s_configmap": True,
            "has_k8s_ingress": False,
            "has_k8s_probes": True,
            "has_alertmanager": False,
            "has_dockerignore": True,
            "has_docker_healthcheck": True,
            "producer_consumer_files": True,
            "has_openapi_files": True,
            "has_ci_basic_jobs": True,
            "has_ci_auto_triggers": True,
            "has_ci_steps": True,
            "has_ci_tests": True,
            "test_coverage_percent": 65,
            "has_helm_or_k8s": True,
            "has_git_hooks": True,
            # Testing
            "has_testcontainers": False,
            "has_contract_tests": False,
            # SQL
            "has_composite_indexes": False,
            "has_partial_indexes": False,
            # OOP
            "has_refactoring_commits": True,
            # Senior-level CI/CD flags
            "has_reusable_ci_workflows": True,
            "has_canary_deployment": False,
            "has_rollback_config": True,
            # Senior-level Python
            "has_clean_arch_structure": True,
            "has_perf_profiling": True,
            # Code review
            "has_codeowners": True,
            # K8s Senior (mostly not yet)
            "has_k8s_rbac": False,
            "has_k8s_gitops": False,
            "has_k8s_service_mesh": False,
            # Microservices Senior
            "has_service_mesh": False,
            "has_central_monitoring": True,
            # REST API Senior
            "has_api_gateway": False,
            # Redis Senior
            "has_redis_cluster": False,
            "has_redis_load_tests": False,
            # Message brokers Senior
            "has_event_sourcing": False,
            "has_throughput_tests": False,
        },
        # AST-метрики кода (py_has_async, py_type_hints_ratio)
        "ast_metrics": {
            "async_functions_count": 18,
            "total_functions": 72,
            "annotated_functions": 59,
            "type_hints_ratio": 82.0,
            "test_coverage": 75,
            "has_async_functions": True,
            "has_type_hints_ratio": 82,
            "has_cache_decorator": True,
            "has_http_client": True,
            "has_retry_timeout": True,
            "has_mocks": True,
            "has_integration_tests": True,
            # OOP / architecture
            "has_classes": True,
            "try_except_count": 12,
            "has_pydantic_models": True,
            "has_abstract_classes": 3,
            "has_joins_orm": True,
            "repository_pattern": True,
            "dependency_injection": True,
            "avg_method_lines": 22,
            "separation_concerns": True,
            "uses_mocks": True,
            # Microservices
            "has_correlation_id": True,
            "has_json_logs": True,
            # Monitoring
            "prometheus_metrics_count": 8,
            "has_basic_metrics": True,
            # Linux / scripting
            "has_subprocess_usage": 5,
            # Testing
            "parametrize_count": 6,
            # REST API
            "has_restful_urls": True,
            "has_http_status_codes": True,
            "has_separate_schemas": True,
            "has_jwt_auth": True,
            "has_api_versioning": True,
            # Message brokers
            "has_broker_ack": True,
            "has_dlq": True,
            "has_retry_backoff": True,
            # Redis
            "has_ttl_cache": True,
            "has_ttl_specified": True,
            "has_cache_invalidation": True,
            "has_pubsub": True,
            "has_distributed_lock": True,
            # Git quality
            "git_meaningful_messages_ratio": 88.0,
            # SQL
            "has_window_cte": True,
            # Python Senior
            "has_custom_middleware": True,
            # OOP
            "has_abstract_classes": 3,
            "has_oop_patterns": True,
        },
    }


def build_bpm_data() -> dict:
    """Собирает bpm_data.json: задачи с датами и статусами."""
    tasks = []
    for idx, task in enumerate(BPM_TASKS):
        created = PERIOD_START + timedelta(days=idx * 2)
        due = created + timedelta(days=5 + RNG.randint(0, 5))
        status = task["status"]
        is_overdue = task["is_overdue"]
        if status == "done":
            # Просроченная задача завершена после дедлайна
            completed = due + timedelta(days=task["delay_days"]) if is_overdue else due - timedelta(days=RNG.randint(0, 2))
        else:
            completed = None

        tasks.append({
            "id": task["id"],
            "title": task["title"],
            "description": task["description"],
            "status": status,
            "priority": task["priority"],
            "assignee_id": AUTHOR_ID,
            "created_at": created.strftime("%Y-%m-%d"),
            "due_date": due.strftime("%Y-%m-%d"),
            "completed_at": completed.strftime("%Y-%m-%d") if completed else None,
            "is_overdue": is_overdue,
            "risk_comment": task["risk_comment"],
        })

    return {
        "employee_id": AUTHOR_ID,
        "period_start": PERIOD_START.strftime("%Y-%m-%d"),
        "period_end": PERIOD_END.strftime("%Y-%m-%d"),
        "tasks": tasks,
    }


def build_hr_data() -> dict:
    """Собирает hr_data.json: ответы на HR-вопросы по индикаторам."""
    return {
        "employee_id": AUTHOR_ID,
        "interview_date": PERIOD_END.strftime("%Y-%m-%d"),
        "interviewer": "HR-001",
        # Ключ — indicator_id из эталона, значение — ответ "yes"/"no"
        "answers": HR_ANSWERS,
    }


def build_artifacts() -> dict:
    """Собирает artifacts.json: форматированные тексты для LLM-анализа."""
    return {
        "employee_id": AUTHOR_ID,
        # PR-описания для анализа качества коммуникации и структуры
        "pr_descriptions": [
            {
                "pr_id": pr["pr_id"],
                "title": pr["title"],
                "body": pr["body"],
                "author_id": pr["author_id"],
            }
            for pr in PR_DATA
        ],
        # Комментарии автора в чужих PR — для оценки глубины код-ревью
        "review_comments_by_author": REVIEW_COMMENTS,
        # Dockerfile для анализа best practices
        "dockerfile_content": DOCKERFILE_CONTENT,
        # Техническая документация для оценки Communication Middle
        "readme_content": README_CONTENT,
        "adr_content": ADR_CONTENT,
        # Комментарии в BPM-задачах
        "bpm_comments": BPM_COMMENTS,
    }


def main():
    """Генерирует все четыре синтетических файла."""
    os.makedirs(OUT_DIR, exist_ok=True)
    print("[generate_synthetic_data] Генерация синтетических данных...")

    datasets = {
        "git_data.json":      build_git_data(),
        "bpm_data.json":      build_bpm_data(),
        "hr_data.json":       build_hr_data(),
        "artifacts.json":     build_artifacts(),
    }

    for filename, data in datasets.items():
        path = os.path.join(OUT_DIR, filename)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"  [OK] {path}")

    # Краткая статистика для контроля
    git = datasets["git_data.json"]
    commits = git["commits"]
    short = sum(1 for c in commits if len(c["message"]) < 10)
    import re
    conv_pat = re.compile(r"^(feat|fix|chore|refactor|docs|test|ci|perf|build)(\(.+\))?:")
    conventional = sum(1 for c in commits if conv_pat.match(c["message"]))
    stoplist_set = {"fix", "wip", "test", "update", "...", ".", "changes"}
    stoplist = sum(1 for c in commits if c["message"].strip().lower() in stoplist_set)

    lines = [p["lines_added"] + p["lines_deleted"] for p in git["pull_requests"]]
    import statistics
    median_lines = statistics.median(lines)

    print(f"\n  Статистика коммитов ({len(commits)} всего):")
    print(f"    Conventional commits: {conventional} ({conventional/len(commits)*100:.1f}%)")
    print(f"    Stop-list commits:    {stoplist} ({stoplist/len(commits)*100:.1f}%)")
    print(f"    Короткие (<10 симв.): {short} ({short/len(commits)*100:.1f}%)")
    print(f"  Медиана строк в PR: {median_lines}")
    print("[generate_synthetic_data] Готово.\n")


if __name__ == "__main__":
    main()
