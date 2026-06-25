"""
worker.py — Celery-приложение для фонового выполнения оценки компетенций.

Запуск воркера (из корня проекта, при запущенном Redis):
    celery -A src.worker worker --loglevel=info

Запуск с несколькими параллельными воркерами:
    celery -A src.worker worker --loglevel=info --concurrency=4

Мониторинг (веб-интерфейс Flower, опционально):
    pip install flower
    celery -A src.worker flower --port=5555

Конфигурация:
    REDIS_URL задаётся в .env (по умолчанию redis://localhost:6379/0).
    Та же очередь используется и как broker, и как result backend.
"""

import os
import sys
from pathlib import Path

# Гарантируем что корень проекта в PYTHONPATH при запуске воркера напрямую
PROJECT_ROOT = Path(__file__).parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from celery import Celery

# Читаем REDIS_URL из окружения напрямую, чтобы избежать
# циклического импорта (config → pydantic_settings → ...),
# который может возникнуть при холодном старте воркера.
_redis_url = os.environ.get("REDIS_URL", "redis://localhost:6379/0")

celery_app = Celery(
    "assessment_worker",
    broker=_redis_url,
    backend=_redis_url,
    include=["src.tasks"],
)

celery_app.conf.update(
    # Сериализация
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],

    # Часовой пояс
    timezone="UTC",
    enable_utc=True,

    # Трекинг: позволяет видеть статус STARTED (не только PENDING/SUCCESS/FAILURE)
    task_track_started=True,

    # Хранить результаты 24 часа
    result_expires=86400,

    # Очередь по умолчанию
    task_default_queue="assessment",

    # Retry policy: при потере связи с Redis — 3 попытки с экспоненциальным backoff
    broker_connection_retry_on_startup=True,
    broker_connection_max_retries=3,
)
