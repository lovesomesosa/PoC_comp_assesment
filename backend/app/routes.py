# -*- coding: utf-8 -*-
import asyncio
import logging
import os
import sys
from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query, status
from fastapi.responses import Response
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from .auth import create_access_token, get_current_user, hash_password, verify_password
from src.tasks import run_assessment_task
from celery.result import AsyncResult
from src.worker import celery_app as _celery_app
from .config import settings
from .database import get_db
from .models import (
    Assessment, AuditLog, Competency,
    EtalonVersion, ImportJob, Indicator, IndicatorValue,
    Settings as SettingsModel, User,
)
from .schemas import (
    AssessmentOut,
    AssessmentSummary,
    CompetencyOut,
    DynamicsPoint,
    DynamicsResponse,
    EtalonVersionOut,
    ExplanationOut,
    GithubImportRequest,
    GithubImportResponse,
    HealthResponse,
    IndicatorExplanation,
    IndicatorOut,
    PaginatedAssessments,
    RegisterRequest,
    RunAssessmentRequest,
    RunAssessmentResponse,
    SkillDynamicsPoint,
    SkillSummary,
    SourceStatusItem,
    SourceStatusResponse,
    TaskStatusResponse,
    TokenResponse,
    UserOut,
    UserProfileOut,
    WeightsUpdateRequest,
    WeightsUpdateResponse,
)
from .utils import generate_pdf_report

logger = logging.getLogger(__name__)

router = APIRouter()


# ── Helpers ───────────────────────────────────────────────────────────────────

async def _audit(
    db: AsyncSession,
    user_id: Optional[int],
    action: str,
    entity_type: Optional[str] = None,
    entity_id: Optional[int] = None,
    details: Optional[dict] = None,
) -> None:
    log = AuditLog(
        user_id=user_id,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        details=details or {},
    )
    db.add(log)
    await db.commit()


# ── Auth ──────────────────────────────────────────────────────────────────────

@router.post("/auth/register", response_model=UserOut, status_code=status.HTTP_201_CREATED, tags=["auth"])
async def register(body: RegisterRequest, db: AsyncSession = Depends(get_db)):
    # Проверка уникальности
    dup = await db.execute(
        select(User).where(
            (User.username == body.username) | (User.email == body.email)
        )
    )
    if dup.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Пользователь с таким username или email уже существует")

    user = User(
        username=body.username,
        email=body.email,
        password_hash=hash_password(body.password),
        full_name=body.full_name,
        role_id=2,  # роль "user"
        expected_grade=body.expected_grade or "Middle",
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    await _audit(db, user.id, "register", "user", user.id)
    return user


@router.post("/auth/login", response_model=TokenResponse, tags=["auth"])
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(User).where(User.username == form_data.username))
    user = result.scalar_one_or_none()
    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Неверный логин или пароль")

    token = create_access_token({"sub": str(user.id)})
    await _audit(db, user.id, "login", "user", user.id)
    return TokenResponse(access_token=token)


@router.get("/auth/me", response_model=UserOut, tags=["auth"])
async def me(current_user: User = Depends(get_current_user)):
    return current_user


# ── Assessments ───────────────────────────────────────────────────────────────

@router.post("/assessments/run", response_model=RunAssessmentResponse, tags=["assessments"])
async def run_assessment(
    body: RunAssessmentRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    now = datetime.now(timezone.utc)
    period_end   = body.period_end   or now
    period_start = body.period_start or (period_end - timedelta(days=30))
    grade = body.expected_grade or current_user.expected_grade or "Middle"

    assessment = Assessment(
        user_id=current_user.id,
        period_start=period_start,
        period_end=period_end,
        expected_grade=grade,
        status="pending",
        created_by=current_user.id,
    )
    db.add(assessment)
    await db.commit()
    await db.refresh(assessment)

    # Отправляем задачу в Redis-очередь; Celery-воркер выполнит её асинхронно.
    # Даты сериализуем в ISO 8601 — Celery передаёт аргументы через JSON.
    task = run_assessment_task.delay(
        assessment_id=assessment.id,
        user_id=current_user.id,
        expected_grade=grade,
        period_start_str=period_start.isoformat(),
        period_end_str=period_end.isoformat(),
    )

    await _audit(db, current_user.id, "run_assessment", "assessment", assessment.id,
                 {"grade": grade, "task_id": task.id})
    logger.info("Оценка #%d → задача Celery %s", assessment.id, task.id)

    return RunAssessmentResponse(
        assessment_id=assessment.id,
        task_id=task.id,
        status="pending",
        message=f"Задача поставлена в очередь (task_id={task.id}). "
                f"Статус: GET /tasks/{task.id}",
    )


@router.get("/tasks/{task_id}", response_model=TaskStatusResponse, tags=["assessments"])
async def get_task_status(
    task_id: str,
    current_user: User = Depends(get_current_user),
):
    """
    Статус фоновой задачи Celery.

    Возможные состояния:
        PENDING  — задача в очереди, воркер ещё не взял её
        STARTED  — воркер выполняет задачу прямо сейчас
        SUCCESS  — задача завершена успешно; результат в поле result
        FAILURE  — задача провалилась; сообщение об ошибке в поле error
        REVOKED  — задача была отменена
    """
    res = AsyncResult(task_id, app=_celery_app)
    state = res.state

    result = None
    error  = None

    if state == "SUCCESS":
        result = res.result if isinstance(res.result, dict) else {"raw": str(res.result)}
    elif state == "FAILURE":
        error = str(res.result)

    assessment_id = result.get("assessment_id") if result else None

    return TaskStatusResponse(
        task_id=task_id,
        state=state,
        assessment_id=assessment_id,
        result=result,
        error=error,
    )


@router.get("/assessments/user/history", response_model=PaginatedAssessments, tags=["assessments"])
async def history(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    offset = (page - 1) * page_size

    count_result = await db.execute(
        select(func.count()).select_from(Assessment).where(Assessment.user_id == current_user.id)
    )
    total = count_result.scalar_one()

    rows = await db.execute(
        select(Assessment)
        .where(Assessment.user_id == current_user.id)
        .order_by(Assessment.created_at.desc())
        .offset(offset)
        .limit(page_size)
    )
    assessments = rows.scalars().all()

    return PaginatedAssessments(
        total=total,
        page=page,
        page_size=page_size,
        items=[AssessmentSummary.model_validate(a) for a in assessments],
    )


@router.get("/assessments/user/dynamics", response_model=DynamicsResponse, tags=["assessments"])
async def dynamics(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    rows = await db.execute(
        select(Assessment)
        .where(
            Assessment.user_id == current_user.id,
            Assessment.status == "completed",
        )
        .options(selectinload(Assessment.skills))
        .order_by(Assessment.evaluated_at.asc())
    )
    assessments = rows.scalars().all()

    series = []
    for a in assessments:
        skill_points = [
            SkillDynamicsPoint(
                skill_id=sk.skill_id,
                display_name=sk.display_name,
                skill_score=sk.skill_score,
                status=sk.status,
            )
            for sk in a.skills
        ]
        series.append(
            DynamicsPoint(
                assessment_id=a.id,
                period_start=a.period_start,
                period_end=a.period_end,
                evaluated_at=a.evaluated_at,
                overall_score=a.overall_score,
                skills=skill_points,
            )
        )

    return DynamicsResponse(series=series)


@router.get("/assessments/{assessment_id}", response_model=AssessmentOut, tags=["assessments"])
async def get_assessment(
    assessment_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Assessment)
        .where(Assessment.id == assessment_id)
        .options(
            selectinload(Assessment.skills),
            selectinload(Assessment.indicator_values),
        )
    )
    assessment = result.scalar_one_or_none()
    if assessment is None:
        raise HTTPException(status_code=404, detail="Оценка не найдена")
    if assessment.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Нет доступа к этой оценке")

    return AssessmentOut.model_validate(assessment)


# ── Reports ───────────────────────────────────────────────────────────────────

@router.get("/reports/{assessment_id}/download", tags=["reports"])
async def download_report(
    assessment_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Assessment)
        .where(Assessment.id == assessment_id)
        .options(
            selectinload(Assessment.skills),
            selectinload(Assessment.indicator_values),
        )
    )
    assessment = result.scalar_one_or_none()
    if assessment is None:
        raise HTTPException(status_code=404, detail="Оценка не найдена")
    if assessment.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Нет доступа к этой оценке")
    if assessment.status != "completed":
        raise HTTPException(status_code=400, detail="Отчёт доступен только для завершённых оценок")

    assessment_data = {
        "user_full_name": current_user.full_name,
        "user_username": current_user.username,
        "expected_grade": current_user.expected_grade,
        "period_start": assessment.period_start,
        "period_end": assessment.period_end,
        "evaluated_at": assessment.evaluated_at,
        "overall_score": assessment.overall_score,
        "status": assessment.status,
        "skills": [
            {
                "skill_id": sk.skill_id,
                "skill_name": sk.skill_name,
                "display_name": sk.display_name,
                "skill_type": sk.skill_type,
                "skill_score": sk.skill_score,
                "met_expected": sk.met_expected,
                "total_expected": sk.total_expected,
                "status": sk.status,
            }
            for sk in assessment.skills
        ],
        "indicator_values": [
            {
                "indicator_id": iv.indicator_id,
                "data_source": iv.data_source,
                "actual_value": iv.actual_value,
                "met": iv.met,
                "confidence": iv.confidence,
                "reasoning": iv.reasoning,
            }
            for iv in assessment.indicator_values
        ],
    }

    try:
        pdf_bytes = generate_pdf_report(assessment_data)
    except Exception as exc:
        logger.exception("Ошибка генерации PDF для assessment_id=%d", assessment_id)
        raise HTTPException(status_code=500, detail=f"Ошибка генерации PDF: {exc}")

    filename = f"assessment_{assessment_id}_report.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


# ── Users ─────────────────────────────────────────────────────────────────────

@router.get("/users", response_model=list[UserOut], tags=["users"])
async def list_users(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Список всех специалистов с expected_grade. Доступно авторизованным пользователям."""
    result = await db.execute(select(User).order_by(User.username))
    return result.scalars().all()


@router.get("/users/{user_id}/profile", response_model=UserProfileOut, tags=["users"])
async def get_user_profile(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Профиль специалиста: данные пользователя + последняя завершённая оценка (29 компетенций)."""
    user_result = await db.execute(select(User).where(User.id == user_id))
    user = user_result.scalar_one_or_none()
    if user is None:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    latest_result = await db.execute(
        select(Assessment)
        .where(Assessment.user_id == user_id, Assessment.status == "completed")
        .options(selectinload(Assessment.skills))
        .order_by(Assessment.evaluated_at.desc())
        .limit(1)
    )
    latest = latest_result.scalar_one_or_none()

    skills_summary = []
    if latest:
        skills_summary = [
            SkillSummary(
                skill_id=sk.skill_id,
                display_name=sk.display_name,
                skill_score=sk.skill_score,
                status=sk.status,
                skill_type=sk.skill_type,
            )
            for sk in latest.skills
        ]

    return UserProfileOut(
        id=user.id,
        username=user.username,
        full_name=user.full_name,
        expected_grade=user.expected_grade,
        latest_assessment=AssessmentSummary.model_validate(latest) if latest else None,
        skills_summary=skills_summary,
    )


# ── Explanation ────────────────────────────────────────────────────────────────

@router.get("/assessments/{assessment_id}/explanation", response_model=ExplanationOut, tags=["assessments"])
async def get_explanation(
    assessment_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Объяснение оценки: reasoning и confidence для llm_analysis-индикаторов.
    Данные формируются TextAnalyzer'ом во время оценки и хранятся в indicator_values.
    """
    assessment_result = await db.execute(
        select(Assessment).where(Assessment.id == assessment_id)
    )
    assessment = assessment_result.scalar_one_or_none()
    if assessment is None:
        raise HTTPException(status_code=404, detail="Оценка не найдена")
    if assessment.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Нет доступа к этой оценке")

    iv_result = await db.execute(
        select(IndicatorValue)
        .where(
            IndicatorValue.assessment_id == assessment_id,
            IndicatorValue.reasoning.isnot(None),
        )
        .order_by(IndicatorValue.indicator_id)
    )
    indicator_values = iv_result.scalars().all()

    return ExplanationOut(
        assessment_id=assessment_id,
        total=len(indicator_values),
        indicators=[
            IndicatorExplanation(
                indicator_id=iv.indicator_id,
                met=iv.met,
                reasoning=iv.reasoning,
                evidence_refs=iv.evidence_refs,
                confidence=iv.confidence,
            )
            for iv in indicator_values
        ],
    )


# ── Reference profiles ─────────────────────────────────────────────────────────

@router.get("/reference-profiles", response_model=list[EtalonVersionOut], tags=["etalon"])
async def list_reference_profiles(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Список версий эталонного профиля компетенций, хранящихся в БД."""
    result = await db.execute(
        select(EtalonVersion).order_by(EtalonVersion.created_at.desc())
    )
    return result.scalars().all()


# ── Sources ────────────────────────────────────────────────────────────────────

@router.get("/sources/status", response_model=SourceStatusResponse, tags=["sources"])
async def get_sources_status(
    current_user: User = Depends(get_current_user),
):
    """
    Статус подключённых источников данных.

    GitHub: активен если задан GITHUB_TOKEN в .env.
    BPM: в прототипе всегда inactive — используются JSON-фикстуры.
    """
    github_active = bool(settings.GITHUB_TOKEN)
    return SourceStatusResponse(
        sources=[
            SourceStatusItem(
                name="GitHub",
                type="git",
                status="active" if github_active else "inactive",
                details=(
                    "Live-интеграция через PyGitHub (github_importer.py)"
                    if github_active
                    else "GITHUB_TOKEN не задан в .env — доступен только импорт публичных репозиториев"
                ),
            ),
            SourceStatusItem(
                name="BPM / Task Tracker",
                type="bpm",
                status="inactive",
                details=(
                    "Прототип: используются JSON-фикстуры (data/synthetic/bpm_data.json). "
                    "TODO: реализовать live-интеграцию с Jira / YouTrack / ClickUp."
                ),
            ),
        ]
    )


@router.post("/sources/sync", tags=["sources"])
async def sync_sources(
    current_user: User = Depends(get_current_user),
):
    """
    Запуск синхронизации данных из BPM-системы.

    TODO (целевая система): реализовать вызов BPM API и сохранение данных в task_comments.
    В прототипе BPM-данные загружаются из data/synthetic/bpm_data.json вручную.
    GitHub-импорт доступен отдельно через POST /import/github.
    """
    return {
        "status": "stub",
        "message": (
            "BPM-синхронизация не реализована в прототипе. "
            "Используйте JSON-фикстуры в data/synthetic/bpm_data.json."
        ),
        "todo": "Реализовать интеграцию с BPM API (Jira / YouTrack / ClickUp) "
                "и сохранение комментариев в таблицу task_comments.",
    }


# ── Weights / model config ─────────────────────────────────────────────────────

@router.post("/weights/update", response_model=WeightsUpdateResponse, tags=["config"])
async def update_weights(
    body: WeightsUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Обновление параметров модели оценки (порог meets и бонусный коэффициент).
    Значения сохраняются в таблице settings.

    TODO: передавать параметры из settings в assessment_runner → main.py через env-переменные,
    чтобы evaluate_skill() использовал актуальные значения при каждой оценке.
    """
    updated: dict[str, str] = {}

    async def _upsert(key: str, value: str, description: str) -> None:
        res = await db.execute(select(SettingsModel).where(SettingsModel.key == key))
        setting = res.scalar_one_or_none()
        if setting:
            setting.value = value
        else:
            db.add(SettingsModel(key=key, value=value, description=description))
        updated[key] = value

    if body.meets_threshold is not None:
        if not (0.0 <= body.meets_threshold <= 1.0):
            raise HTTPException(status_code=400, detail="meets_threshold должен быть в диапазоне [0.0, 1.0]")
        await _upsert(
            "meets_threshold",
            str(body.meets_threshold),
            "Порог skill_score для статуса meets (default: 0.7)",
        )

    if body.bonus_coefficient is not None:
        if not (0.0 <= body.bonus_coefficient <= 1.0):
            raise HTTPException(status_code=400, detail="bonus_coefficient должен быть в диапазоне [0.0, 1.0]")
        await _upsert(
            "bonus_coefficient",
            str(body.bonus_coefficient),
            "Коэффициент бонуса за следующий уровень в формуле evaluate_skill (default: 0.5)",
        )

    if not updated:
        raise HTTPException(status_code=400, detail="Не передан ни один параметр для обновления")

    await db.commit()
    await _audit(db, current_user.id, "update_weights", details=updated)

    return WeightsUpdateResponse(
        updated=updated,
        message=f"Обновлено параметров: {len(updated)}. Применятся при следующем запуске оценки.",
    )


# ── GitHub import ──────────────────────────────────────────────────────────────

@router.post("/import/github", response_model=GithubImportResponse, tags=["sources"])
async def import_github(
    body: GithubImportRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Запуск импорта данных из GitHub-репозитория через github_importer.py.
    Выполняется в фоне. Результат сохраняется в data/developers/{author}/.
    После импорта запустите POST /assessments/run для оценки.
    """
    data_dir = body.data_dir or f"data/developers/{body.author}"

    job = ImportJob(
        user_id=current_user.id,
        repo=body.repo,
        author_login=body.author,
        status="pending",
        data_dir=data_dir,
    )
    db.add(job)
    await db.commit()
    await db.refresh(job)

    background_tasks.add_task(_run_github_import, job.id, body.repo, body.author, data_dir)
    await _audit(
        db, current_user.id, "import_github",
        entity_type="import_job", entity_id=job.id,
        details={"repo": body.repo, "author": body.author, "data_dir": data_dir},
    )
    return GithubImportResponse(
        status="scheduled",
        message=f"Импорт репозитория {body.repo} (автор: {body.author}) запущен в фоне.",
        data_dir=data_dir,
    )


async def _run_github_import(job_id: int, repo: str, author: str, data_dir: str) -> None:
    """Фоновая задача: запускает github_importer.py, обновляет статус ImportJob в БД."""
    from .database import AsyncSessionLocal

    async def _set_job_status(status: str, error: Optional[str] = None) -> None:
        async with AsyncSessionLocal() as db:
            res = await db.execute(select(ImportJob).where(ImportJob.id == job_id))
            job = res.scalar_one_or_none()
            if job is None:
                return
            job.status = status
            if status == "running":
                job.started_at = datetime.now(timezone.utc)
            else:
                job.completed_at = datetime.now(timezone.utc)
            if error:
                job.error_message = error[:1000]
            await db.commit()

    await _set_job_status("running")

    cmd = [
        sys.executable, "src/github_importer.py",
        "--repo", repo,
        "--author", author,
        "--out", data_dir,
    ]
    env = os.environ.copy()
    if settings.GITHUB_TOKEN:
        env["GITHUB_TOKEN"] = settings.GITHUB_TOKEN

    proc = await asyncio.create_subprocess_exec(
        *cmd,
        cwd=settings.PROJECT_ROOT,
        env=env,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    stdout, stderr = await proc.communicate()
    if proc.returncode != 0:
        err = stderr.decode("utf-8", errors="replace")[-1000:]
        logger.error("github_importer завершился с ошибкой для %s/%s:\n%s", repo, author, err)
        await _set_job_status("failed", error=err)
    else:
        out = stdout.decode("utf-8", errors="replace").strip()
        logger.info("github_importer успешно завершён: %s/%s → %s\n%s", repo, author, data_dir, out)
        await _set_job_status("completed")


# ── Etalon: competencies / indicators ────────────────────────────────────────

@router.get("/competencies", response_model=list[CompetencyOut], tags=["etalon"])
async def list_competencies(
    type: Optional[str] = Query(None, description="Фильтр по типу: hard | process | soft"),
    db: AsyncSession = Depends(get_db),
):
    """Список всех компетенций эталонного профиля (без индикаторов)."""
    q = select(Competency)
    if type:
        q = q.where(Competency.type == type)
    q = q.order_by(Competency.type, Competency.skill_id)
    result = await db.execute(q)
    competencies = result.scalars().all()
    # Возвращаем без indicators — они загружаются отдельным эндпоинтом
    return [
        CompetencyOut(
            id=c.id, skill_id=c.skill_id, name=c.name,
            display_name=c.display_name, type=c.type, max_level=c.max_level,
            indicators=[],
        )
        for c in competencies
    ]


@router.get("/competencies/{skill_id}", response_model=CompetencyOut, tags=["etalon"])
async def get_competency(
    skill_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Компетенция со всеми индикаторами по skill_id."""
    result = await db.execute(
        select(Competency)
        .where(Competency.skill_id == skill_id)
        .options(selectinload(Competency.indicators))
    )
    comp = result.scalar_one_or_none()
    if comp is None:
        raise HTTPException(status_code=404, detail=f"Компетенция '{skill_id}' не найдена")
    return comp


@router.get("/indicators", response_model=list[IndicatorOut], tags=["etalon"])
async def list_indicators(
    skill_id: Optional[str] = Query(None, description="Фильтр по skill_id компетенции"),
    data_source: Optional[str] = Query(None, description="Фильтр по источнику данных"),
    level_num: Optional[int] = Query(None, description="Фильтр по номеру уровня (1–4)"),
    db: AsyncSession = Depends(get_db),
):
    """Список индикаторов с опциональными фильтрами."""
    q = select(Indicator).join(Competency)
    if skill_id:
        q = q.where(Competency.skill_id == skill_id)
    if data_source:
        q = q.where(Indicator.data_source == data_source)
    if level_num is not None:
        q = q.where(Indicator.level_num == level_num)
    q = q.order_by(Competency.skill_id, Indicator.level_num, Indicator.indicator_id)
    result = await db.execute(q)
    return result.scalars().all()


# ── Health ────────────────────────────────────────────────────────────────────

@router.get("/health", response_model=HealthResponse, tags=["system"])
async def health(db: AsyncSession = Depends(get_db)):
    try:
        await db.execute(select(func.now()))
        db_status = "ok"
    except Exception as exc:
        logger.error("БД недоступна: %s", exc)
        db_status = "error"

    return HealthResponse(
        status="ok" if db_status == "ok" else "degraded",
        db=db_status,
    )
