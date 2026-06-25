# -*- coding: utf-8 -*-
"""
assessment_runner.py — запускает пайплайн прототипа и сохраняет результаты в БД.

Поток работы:
  1. Обновить статус assessment → "running".
  2. Запустить subprocess python main.py (с env-переменными и аргументами режима).
  3. Прочитать data/actual_profiles/evaluation_result.json и employee_profile.json.
  4. Загрузить или создать EtalonVersion по файлу config/etalon_full.json.
  5. Записать AssessmentSkill и IndicatorValue.
  6. Обновить Assessment.status → "completed".
  При ошибке → "failed" + error_message.

Режим запуска определяется настройкой AGENT_MODE:
  "rules" → python main.py --use-agents --mode rules  (быстро, без LLM)
  "llm"   → python main.py --use-agents --mode llm    (с LLM через OpenRouter)
  "legacy"→ python main.py                             (старый скриптовый пайплайн)
"""
import asyncio
import json
import logging
import os
import sys
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .config import settings
from .database import AsyncSessionLocal
from .models import Artifact, Assessment, AssessmentSkill, EtalonVersion, IndicatorValue

logger = logging.getLogger(__name__)


def _load_json(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _build_pipeline_cmd(grade: str = "Middle") -> list[str]:
    """Собирает список аргументов для subprocess в зависимости от AGENT_MODE."""
    mode = (settings.AGENT_MODE or "llm").lower().strip()

    if mode == "legacy":
        return [sys.executable, "main.py"]

    if mode == "rules":
        return [sys.executable, "main.py", "--use-agents", "--mode", "rules", "--grade", grade]

    return [sys.executable, "main.py", "--use-agents", "--mode", "llm", "--grade", grade]


async def _set_status(
    db: AsyncSession,
    assessment_id: int,
    status: str,
    error: Optional[str] = None,
    overall_score: Optional[float] = None,
    evaluated_at: Optional[datetime] = None,
) -> None:
    result = await db.execute(
        select(Assessment).where(Assessment.id == assessment_id)
    )
    assessment = result.scalar_one_or_none()
    if assessment is None:
        return
    assessment.status = status
    if error is not None:
        assessment.error_message = error
    if overall_score is not None:
        assessment.overall_score = overall_score
    if evaluated_at is not None:
        assessment.evaluated_at = evaluated_at
    await db.commit()


async def _get_or_create_etalon_version(db: AsyncSession, project_root: str) -> Optional[int]:
    """Возвращает id активной EtalonVersion, создавая новую, если нужно."""
    etalon_path = os.path.join(project_root, "config", "etalon_full.json")
    if not os.path.exists(etalon_path):
        logger.warning("Файл эталона не найден: %s", etalon_path)
        return None

    etalon_data = _load_json(etalon_path)
    version_tag = etalon_data.get("version", "1.0")

    result = await db.execute(
        select(EtalonVersion).where(
            EtalonVersion.version == version_tag,
            EtalonVersion.is_active == True,
        )
    )
    existing = result.scalar_one_or_none()
    if existing:
        return existing.id

    ev = EtalonVersion(
        version=version_tag,
        description=etalon_data.get("description"),
        meta={k: v for k, v in etalon_data.items() if k not in ("skills", "description")},
        is_active=True,
    )
    db.add(ev)
    await db.commit()
    await db.refresh(ev)
    return ev.id


async def _save_results(
    db: AsyncSession,
    assessment_id: int,
    eval_result: dict,
    employee_profile: Optional[dict],
    etalon_version_id: Optional[int],
    expected_grade: Optional[str] = None,
) -> None:
    """Записывает навыки, индикаторы и LLM-артефакты в БД."""
    result = await db.execute(
        select(Assessment).where(Assessment.id == assessment_id)
    )
    assessment = result.scalar_one_or_none()
    if assessment is None:
        raise ValueError(f"Assessment {assessment_id} не найден")

    if etalon_version_id:
        assessment.etalon_version_id = etalon_version_id
    if expected_grade:
        assessment.expected_grade = expected_grade

    skills_data: dict = eval_result.get("skills", {})
    llm_details: dict = (employee_profile or {}).get("llm_details", {})

    # Сохраняем Artifact для каждого llm_analysis-индикатора
    for ind_id, detail in llm_details.items():
        artifacts_text = detail.get("artifacts_text", "")
        if artifacts_text:
            db.add(Artifact(
                assessment_id=assessment_id,
                artifact_type="llm_context",
                external_id=ind_id,
                content=artifacts_text,
                metadata_={"source": detail.get("source", "rules")},
            ))

    for skill_key, skill_info in skills_data.items():
        sk = AssessmentSkill(
            assessment_id=assessment_id,
            skill_id=skill_key,
            skill_name=skill_info.get("skill_name"),
            display_name=skill_info.get("display_name"),
            skill_type=skill_info.get("type"),
            expected_level=_coerce_int(skill_info.get("expected_level")),
            achieved_level=_coerce_int(skill_info.get("achieved_level")),
            skill_score=_coerce_float(skill_info.get("skill_score")),
            met_expected=_coerce_int(skill_info.get("met_expected")),
            total_expected=_coerce_int(skill_info.get("total_expected")),
            met_next=_coerce_int(skill_info.get("met_next")),
            status=skill_info.get("status"),
        )
        db.add(sk)

        for ind in skill_info.get("indicators_detail", []):
            ind_id = ind.get("indicator_id", "")
            llm_detail = llm_details.get(ind_id, {})
            iv = IndicatorValue(
                assessment_id=assessment_id,
                indicator_id=ind_id,
                actual_value=ind.get("actual_value"),
                met=ind.get("met"),
                reasoning=llm_detail.get("reasoning"),
                evidence_refs=llm_detail.get("evidence_refs"),
                confidence=_coerce_float(llm_detail.get("confidence")),
                data_source=ind.get("data_source"),
            )
            db.add(iv)

    await db.commit()


def _coerce_int(v) -> Optional[int]:
    try:
        return int(v) if v is not None else None
    except (TypeError, ValueError):
        return None


def _coerce_float(v) -> Optional[float]:
    try:
        return float(v) if v is not None else None
    except (TypeError, ValueError):
        return None


async def run_pipeline_and_save(
    assessment_id: int,
    user_id: int,
    expected_grade: str,
    period_start: Optional[datetime],
    period_end: Optional[datetime],
) -> None:
    """Точка входа для BackgroundTask."""
    project_root = settings.PROJECT_ROOT
    eval_result_path = os.path.join(project_root, "data", "actual_profiles", "evaluation_result.json")
    employee_profile_path = os.path.join(project_root, "data", "actual_profiles", "employee_profile.json")

    async with AsyncSessionLocal() as db:
        await _set_status(db, assessment_id, "running")

    # ── Env-переменные для пайплайна ──────────────────────────────────────────
    pipeline_env = os.environ.copy()
    pipeline_env["ASSESSMENT_USER_ID"] = str(user_id)
    pipeline_env["ASSESSMENT_GRADE"] = expected_grade
    if period_start:
        pipeline_env["ASSESSMENT_PERIOD_START"] = period_start.strftime("%Y-%m-%d")
    if period_end:
        pipeline_env["ASSESSMENT_PERIOD_END"] = period_end.strftime("%Y-%m-%d")
    if settings.OPENROUTER_API_KEY:
        pipeline_env["OPENROUTER_API_KEY"] = settings.OPENROUTER_API_KEY
        pipeline_env["OPENROUTER_MODEL"] = settings.OPENROUTER_MODEL

    cmd = _build_pipeline_cmd(grade=expected_grade)
    logger.info(
        "Запуск пайплайна: %s | assessment_id=%s, grade=%s, mode=%s",
        " ".join(cmd), assessment_id, expected_grade, settings.AGENT_MODE,
    )

    try:
        proc = await asyncio.create_subprocess_exec(
            *cmd,
            cwd=project_root,
            env=pipeline_env,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, stderr = await proc.communicate()

        if stdout:
            logger.info("STDOUT пайплайна:\n%s", stdout.decode("utf-8", errors="replace"))

        if proc.returncode != 0:
            err_msg = stderr.decode("utf-8", errors="replace")[-2000:]
            logger.error("Пайплайн завершился с ошибкой (код %d):\n%s", proc.returncode, err_msg)
            async with AsyncSessionLocal() as db:
                await _set_status(db, assessment_id, "failed", error=err_msg)
            return

        logger.info("Пайплайн завершён успешно для assessment_id=%s", assessment_id)

        if not os.path.exists(eval_result_path):
            raise FileNotFoundError(f"Файл результатов не найден: {eval_result_path}")

        eval_result = _load_json(eval_result_path)
        employee_profile = _load_json(employee_profile_path) if os.path.exists(employee_profile_path) else None

        overall_score = _coerce_float(eval_result.get("overall_score"))
        evaluated_at_str = eval_result.get("evaluated_at")
        evaluated_at = None
        if evaluated_at_str:
            try:
                evaluated_at = datetime.fromisoformat(evaluated_at_str.replace("Z", "+00:00"))
            except ValueError:
                evaluated_at = _now()

        async with AsyncSessionLocal() as db:
            etalon_version_id = await _get_or_create_etalon_version(db, project_root)
            await _save_results(
                db, assessment_id, eval_result, employee_profile,
                etalon_version_id, expected_grade=expected_grade,
            )
            await _set_status(
                db,
                assessment_id,
                "completed",
                overall_score=overall_score,
                evaluated_at=evaluated_at or _now(),
            )

        logger.info("Результаты сохранены в БД для assessment_id=%s", assessment_id)

    except Exception as exc:
        logger.exception("Неожиданная ошибка для assessment_id=%s", assessment_id)
        async with AsyncSessionLocal() as db:
            await _set_status(db, assessment_id, "failed", error=str(exc)[:1000])
