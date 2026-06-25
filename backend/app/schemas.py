# -*- coding: utf-8 -*-
from __future__ import annotations
from datetime import datetime
from typing import Any, Optional
from pydantic import BaseModel, EmailStr, ConfigDict


# ── Auth ──────────────────────────────────────────────────────────────────────

class RegisterRequest(BaseModel):
    username: str
    email: EmailStr
    password: str
    full_name: Optional[str] = None
    expected_grade: Optional[str] = "Middle"


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: str
    full_name: Optional[str]
    expected_grade: Optional[str]
    created_at: datetime


# ── Assessments ───────────────────────────────────────────────────────────────

class RunAssessmentRequest(BaseModel):
    period_start: Optional[datetime] = None
    period_end: Optional[datetime] = None
    expected_grade: Optional[str] = None  # если None — берётся из профиля пользователя


class RunAssessmentResponse(BaseModel):
    assessment_id: int
    task_id: str        # Celery task UUID — используйте для GET /tasks/{task_id}
    status: str
    message: str


class TaskStatusResponse(BaseModel):
    task_id:       str
    state:         str            # PENDING | STARTED | SUCCESS | FAILURE | REVOKED
    assessment_id: Optional[int] = None
    result:        Optional[dict] = None
    error:         Optional[str]  = None


class IndicatorValueOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    indicator_id: str
    actual_value: Optional[Any]
    met: Optional[bool]
    reasoning: Optional[str]
    evidence_refs: Optional[Any]
    confidence: Optional[float]
    data_source: Optional[str]


class AssessmentSkillOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    skill_id: str
    skill_name: Optional[str]
    display_name: Optional[str]
    skill_type: Optional[str]
    achieved_level: Optional[int]
    expected_level: Optional[int]
    skill_score: Optional[float]
    met_expected: Optional[int]
    total_expected: Optional[int]
    met_next: Optional[int]
    status: Optional[str]


class AssessmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    period_start: Optional[datetime]
    period_end: Optional[datetime]
    overall_score: Optional[float]
    status: str
    error_message: Optional[str]
    evaluated_at: Optional[datetime]
    created_at: datetime
    skills: list[AssessmentSkillOut] = []
    indicator_values: list[IndicatorValueOut] = []


class AssessmentSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    period_start: Optional[datetime]
    period_end: Optional[datetime]
    overall_score: Optional[float]
    status: str
    evaluated_at: Optional[datetime]
    created_at: datetime


class PaginatedAssessments(BaseModel):
    total: int
    page: int
    page_size: int
    items: list[AssessmentSummary]


# ── Dynamics ──────────────────────────────────────────────────────────────────

class SkillDynamicsPoint(BaseModel):
    skill_id: str
    display_name: Optional[str]
    skill_score: Optional[float]
    status: Optional[str]


class DynamicsPoint(BaseModel):
    assessment_id: int
    period_start: Optional[datetime]
    period_end: Optional[datetime]
    evaluated_at: Optional[datetime]
    overall_score: Optional[float]
    skills: list[SkillDynamicsPoint]


class DynamicsResponse(BaseModel):
    series: list[DynamicsPoint]


# ── Etalon: competencies / indicators ────────────────────────────────────────

class IndicatorOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    indicator_id: str
    level_key: str
    level_num: int
    description: Optional[str]
    data_source: str
    operator: Optional[str]
    threshold: Optional[Any]
    unit: Optional[str]
    critical: Optional[bool]
    artifacts_hint: Optional[str]
    # llm_prompt опущен — он большой и не нужен в листинге


class CompetencyOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    skill_id: str
    name: str
    display_name: Optional[str]
    type: str
    max_level: int
    indicators: list[IndicatorOut] = []


# ── Users / Profile ───────────────────────────────────────────────────────────

class SkillSummary(BaseModel):
    skill_id: str
    display_name: Optional[str]
    skill_score: Optional[float]
    status: Optional[str]
    skill_type: Optional[str]


class UserProfileOut(BaseModel):
    id: int
    username: str
    full_name: Optional[str]
    expected_grade: Optional[str]
    latest_assessment: Optional[AssessmentSummary] = None
    skills_summary: list[SkillSummary] = []


# ── Explanation ────────────────────────────────────────────────────────────────

class IndicatorExplanation(BaseModel):
    indicator_id: str
    met: Optional[bool]
    reasoning: Optional[str]
    evidence_refs: Optional[Any]
    confidence: Optional[float]


class ExplanationOut(BaseModel):
    assessment_id: int
    total: int
    indicators: list[IndicatorExplanation]


# ── Reference profiles (etalon versions) ──────────────────────────────────────

class EtalonVersionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    version: str
    is_active: bool
    created_at: datetime


# ── Sources ────────────────────────────────────────────────────────────────────

class SourceStatusItem(BaseModel):
    name: str
    type: str          # git | bpm
    status: str        # active | inactive | unknown
    last_sync: Optional[str] = None
    details: Optional[str] = None


class SourceStatusResponse(BaseModel):
    sources: list[SourceStatusItem]


# ── Weights update ─────────────────────────────────────────────────────────────

class WeightsUpdateRequest(BaseModel):
    meets_threshold: Optional[float] = None     # default 0.7, range 0.0–1.0
    bonus_coefficient: Optional[float] = None   # default 0.5, range 0.0–1.0


class WeightsUpdateResponse(BaseModel):
    updated: dict[str, str]
    message: str


# ── GitHub import ──────────────────────────────────────────────────────────────

class GithubImportRequest(BaseModel):
    repo: str             # owner/repo, например "igorbenav/fastcrud"
    author: str           # GitHub-логин разработчика
    data_dir: Optional[str] = None   # куда сохранить; по умолчанию data/developers/{author}


class GithubImportResponse(BaseModel):
    status: str
    message: str
    data_dir: Optional[str] = None


# ── Health ────────────────────────────────────────────────────────────────────

class HealthResponse(BaseModel):
    status: str
    db: str
