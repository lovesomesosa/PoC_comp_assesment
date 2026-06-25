"""
tasks.py — Celery-задачи агентного пайплайна оценки компетенций.

Все задачи являются синхронными обёртками над асинхронными функциями:
asyncio.run() запускает event loop внутри Celery-воркера.

Архитектурная роль:
    FastAPI (POST /assessments/run)
        └─ отправляет задачу в Redis-очередь
               └─ Celery-воркер забирает и выполняет run_assessment_task
                       └─ вызывает run_pipeline_and_save (async)
                               └─ результаты пишутся напрямую в БД (Worker-to-DB)
"""

import asyncio
import logging
from datetime import datetime

from celery import Task

from src.worker import celery_app

logger = logging.getLogger(__name__)


class _AssessmentTask(Task):
    """Базовый класс задачи с логированием жизненного цикла."""

    def on_failure(self, exc, task_id, args, kwargs, einfo):
        assessment_id = kwargs.get("assessment_id") or (args[0] if args else "?")
        logger.error(
            "Задача оценки %s провалилась (assessment_id=%s): %s",
            task_id, assessment_id, exc,
        )

    def on_success(self, retval, task_id, args, kwargs):
        assessment_id = kwargs.get("assessment_id") or (args[0] if args else "?")
        logger.info("Задача оценки %s завершена (assessment_id=%s)", task_id, assessment_id)


@celery_app.task(
    bind=True,
    base=_AssessmentTask,
    name="tasks.run_assessment",
    max_retries=2,
    default_retry_delay=30,
)
def run_assessment_task(
    self: Task,
    assessment_id: int,
    user_id: int,
    expected_grade: str,
    period_start_str: str | None,
    period_end_str: str | None,
) -> dict:
    """
    Запускает полный пайплайн оценки компетенций для одного assessment.

    Параметры даты передаются строками (ISO 8601) — Celery сериализует
    аргументы в JSON, datetime-объекты не поддерживаются напрямую.

    Returns:
        {"assessment_id": int, "status": "completed"}

    При неожиданной ошибке — автоматический retry (max_retries=2).
    Финальный статус assessment ("failed") выставляется внутри run_pipeline_and_save.
    """
    from backend.app.assessment_runner import run_pipeline_and_save

    period_start = datetime.fromisoformat(period_start_str) if period_start_str else None
    period_end   = datetime.fromisoformat(period_end_str)   if period_end_str   else None

    logger.info(
        "Celery-воркер: начинаю оценку assessment_id=%d, grade=%s, user=%d",
        assessment_id, expected_grade, user_id,
    )

    try:
        asyncio.run(
            run_pipeline_and_save(
                assessment_id=assessment_id,
                user_id=user_id,
                expected_grade=expected_grade,
                period_start=period_start,
                period_end=period_end,
            )
        )
    except Exception as exc:
        logger.exception("Ошибка в run_pipeline_and_save (assessment_id=%d)", assessment_id)
        raise self.retry(exc=exc)

    return {"assessment_id": assessment_id, "status": "completed"}
