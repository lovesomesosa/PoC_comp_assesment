# -*- coding: utf-8 -*-
from datetime import datetime, timezone
from sqlalchemy import (
    Column, Integer, String, Text, Float, Boolean,
    DateTime, ForeignKey, UniqueConstraint,
)
from sqlalchemy.orm import relationship
from .database import Base, _is_sqlite

# JSONB для PostgreSQL, JSON для SQLite (прозрачная совместимость)
if _is_sqlite:
    from sqlalchemy import JSON as JSONB
else:
    from sqlalchemy.dialects.postgresql import JSONB


def _now():
    return datetime.now(timezone.utc)


# ── Блок 1: Авторизация ───────────────────────────────────────────────────────

class Role(Base):
    __tablename__ = "roles"

    id          = Column(Integer, primary_key=True, index=True)
    name        = Column(String(50), unique=True, nullable=False)  # user | analyst | admin
    description = Column(Text)

    users = relationship("User", back_populates="role")


class User(Base):
    __tablename__ = "users"

    id            = Column(Integer, primary_key=True, index=True)
    username      = Column(String(100), unique=True, nullable=False, index=True)
    email         = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    full_name     = Column(String(255))
    role_id       = Column(Integer, ForeignKey("roles.id"), nullable=False, default=2)
    expected_grade = Column(String(50), default="Middle")
    created_at    = Column(DateTime(timezone=True), default=_now, nullable=False)
    updated_at    = Column(DateTime(timezone=True), default=_now, onupdate=_now, nullable=False)

    role             = relationship("Role", back_populates="users")
    assessments      = relationship("Assessment", back_populates="user",
                                    foreign_keys="Assessment.user_id")
    developer_profile = relationship("DeveloperProfile", back_populates="user",
                                     uselist=False)
    import_jobs      = relationship("ImportJob", back_populates="user",
                                    foreign_keys="ImportJob.user_id")


# ── Блок 2: Идентификация разработчика ───────────────────────────────────────

class DeveloperProfile(Base):
    """Связь пользователя системы с идентификатором разработчика в GitHub/BPM.

    Отделена от User, так как GitHub-логин — это атрибут роли разработчика,
    а не пользователя системы (3НФ).
    """
    __tablename__ = "developer_profiles"

    id               = Column(Integer, primary_key=True, index=True)
    user_id          = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    github_login     = Column(String(100))          # логин на GitHub
    default_repo     = Column(String(255))           # owner/repo по умолчанию
    last_imported_at = Column(DateTime(timezone=True))

    user = relationship("User", back_populates="developer_profile")


# ── Блок 3: Источники данных и импорт ────────────────────────────────────────

class DataSource(Base):
    """Подключённые источники данных: Git и BPM."""
    __tablename__ = "data_sources"

    id        = Column(Integer, primary_key=True, index=True)
    name      = Column(String(100), nullable=False)
    type      = Column(String(50), nullable=False)   # git | bpm
    config    = Column(JSONB)                        # url, token_ref и т.п.
    is_active = Column(Boolean, default=True, nullable=False)

    import_jobs = relationship("ImportJob", back_populates="data_source")


class ImportJob(Base):
    """Задача импорта данных из внешнего источника (F1, F14).

    Фиксирует каждый запуск github_importer.py: репозиторий, автор, статус,
    директория с данными. Позволяет связать оценку с конкретным набором данных.
    """
    __tablename__ = "import_jobs"

    id             = Column(Integer, primary_key=True, index=True)
    user_id        = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    data_source_id = Column(Integer, ForeignKey("data_sources.id"), nullable=True)
    repo           = Column(String(255))             # owner/repo
    author_login   = Column(String(100))             # GitHub-логин
    status         = Column(String(50), default="pending", nullable=False)
    # pending | running | completed | failed
    data_dir       = Column(String(500))             # куда сохранены JSON-данные
    started_at     = Column(DateTime(timezone=True))
    completed_at   = Column(DateTime(timezone=True))
    error_message  = Column(Text)
    created_at     = Column(DateTime(timezone=True), default=_now, nullable=False)

    user        = relationship("User", back_populates="import_jobs",
                               foreign_keys=[user_id])
    data_source = relationship("DataSource", back_populates="import_jobs")
    assessments = relationship("Assessment", back_populates="import_job")


# ── Блок 4: Эталонная модель компетенций ─────────────────────────────────────

class EtalonVersion(Base):
    """Версия эталонного профиля компетенций.

    Версионирование гарантирует, что изменение эталона не пересчитывает
    исторические оценки. Компетенции и индикаторы нормализованы в отдельных
    таблицах (competencies, indicators) — skills JSONB не используется.
    """
    __tablename__ = "etalon_versions"

    id          = Column(Integer, primary_key=True, index=True)
    version     = Column(String(100), nullable=False, unique=True)
    description = Column(Text)
    meta        = Column(JSONB)          # произвольные метаданные версии
    created_at  = Column(DateTime(timezone=True), default=_now, nullable=False)
    is_active   = Column(Boolean, default=True, nullable=False)

    assessments  = relationship("Assessment", back_populates="etalon_version")
    competencies = relationship("Competency", back_populates="etalon_version")


class Competency(Base):
    """Компетенция эталонного профиля.

    Нормализует блок skills[] из etalon_full.json.
    etalon_version_id — FK для versioned competencies (nullable для совместимости
    с уже загруженными данными без явной версии).
    """
    __tablename__ = "competencies"

    id                = Column(Integer, primary_key=True, index=True)
    skill_id          = Column(String(100), unique=True, nullable=False, index=True)
    etalon_version_id = Column(Integer, ForeignKey("etalon_versions.id"), nullable=True)
    name              = Column(String(255), nullable=False)
    display_name      = Column(String(255))
    type              = Column(String(50), nullable=False)   # hard | process | soft
    max_level         = Column(Integer, nullable=False)      # 1–4

    etalon_version = relationship("EtalonVersion", back_populates="competencies")
    indicators     = relationship("Indicator", back_populates="competency",
                                  cascade="all, delete-orphan")
    levels         = relationship("CompetencyLevel", back_populates="competency",
                                  cascade="all, delete-orphan",
                                  order_by="CompetencyLevel.level_num")


class CompetencyLevel(Base):
    """Описание уровня владения компетенцией (L1–L4).

    Нормализует поля description и detection из levels[] в etalon_full.json.
    Используется для отображения справочника компетенций (F15).
    """
    __tablename__ = "competency_levels"

    id            = Column(Integer, primary_key=True, index=True)
    competency_id = Column(Integer, ForeignKey("competencies.id"), nullable=False, index=True)
    level_num     = Column(Integer, nullable=False)   # 1 | 2 | 3 | 4
    description   = Column(Text)                      # что умеет специалист на этом уровне
    detection     = Column(Text)                      # как определить достижение уровня

    competency = relationship("Competency", back_populates="levels")

    __table_args__ = (
        UniqueConstraint("competency_id", "level_num", name="uq_competency_level"),
    )


class Indicator(Base):
    """Индикатор компетенции — атомарная единица оценки.

    531 индикатор; data_source определяет метод сбора данных.
    llm_prompt заполнен только для data_source=llm_analysis.
    """
    __tablename__ = "indicators"

    id            = Column(Integer, primary_key=True, index=True)
    indicator_id  = Column(String(100), unique=True, nullable=False, index=True)
    competency_id = Column(Integer, ForeignKey("competencies.id"), nullable=False, index=True)
    level_key     = Column(String(10), nullable=False)   # L1 | L2 | L3 | L4
    level_num     = Column(Integer, nullable=False)       # 1 | 2 | 3 | 4
    description   = Column(Text)
    data_source   = Column(String(100), nullable=False)
    operator      = Column(String(10))
    threshold     = Column(JSONB)                         # bool | int | float | str
    unit          = Column(String(50))
    critical      = Column(Boolean, default=False)
    llm_prompt    = Column(Text)
    artifacts_hint = Column(String(100))

    competency = relationship("Competency", back_populates="indicators")


class CompetencyGradeLevel(Base):
    """Ожидаемый уровень компетенции для каждого грейда.

    Нормализует expected_min_level: {Junior:2, Middle:3, ...} из etalon_full.json.
    UNIQUE(competency_id, grade) гарантирует ровно одну запись на пару.
    """
    __tablename__ = "competency_grade_levels"

    id                = Column(Integer, primary_key=True, index=True)
    competency_id     = Column(Integer, ForeignKey("competencies.id"), nullable=False, index=True)
    grade             = Column(String(50), nullable=False)    # Junior | Middle | Senior | Lead
    expected_level_num = Column(Integer, nullable=False)       # 1 | 2 | 3 | 4

    competency = relationship("Competency")

    __table_args__ = (
        UniqueConstraint("competency_id", "grade", name="uq_competency_grade"),
    )


# ── Блок 5: Оценочный пайплайн ───────────────────────────────────────────────

class Assessment(Base):
    """Итоговая оценка специалиста за период.

    expected_grade фиксируется на момент оценки — чтобы историческая запись
    не изменилась при смене грейда пользователя.
    import_job_id — ссылка на импорт данных, использованных для оценки.
    """
    __tablename__ = "assessments"

    id                = Column(Integer, primary_key=True, index=True)
    user_id           = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    etalon_version_id = Column(Integer, ForeignKey("etalon_versions.id"), nullable=True)
    import_job_id     = Column(Integer, ForeignKey("import_jobs.id"), nullable=True)
    period_start      = Column(DateTime(timezone=True))
    period_end        = Column(DateTime(timezone=True))
    expected_grade    = Column(String(50))               # зафиксированный грейд
    overall_score     = Column(Float)
    status            = Column(String(50), default="pending", nullable=False)
    # pending | running | completed | failed
    error_message     = Column(Text)
    evaluated_at      = Column(DateTime(timezone=True))
    created_by        = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at        = Column(DateTime(timezone=True), default=_now, nullable=False)

    user           = relationship("User", back_populates="assessments",
                                  foreign_keys=[user_id])
    creator        = relationship("User", foreign_keys=[created_by])
    etalon_version = relationship("EtalonVersion", back_populates="assessments")
    import_job     = relationship("ImportJob", back_populates="assessments")
    skills         = relationship("AssessmentSkill", back_populates="assessment",
                                  cascade="all, delete-orphan")
    indicator_values = relationship("IndicatorValue", back_populates="assessment",
                                    cascade="all, delete-orphan")
    artifacts      = relationship("Artifact", back_populates="assessment",
                                  cascade="all, delete-orphan")
    agent_results  = relationship("AgentResult", back_populates="assessment",
                                  cascade="all, delete-orphan")


class AssessmentSkill(Base):
    """Результат по одной компетенции в рамках оценки.

    UNIQUE(assessment_id, skill_id) исключает дублирование.
    achieved_level — уровень, фактически подтверждённый артефактами.
    coverage — доля индикаторов, для которых данные существуют (используется
    для определения статуса low_data).
    """
    __tablename__ = "assessment_skills"

    id             = Column(Integer, primary_key=True, index=True)
    assessment_id  = Column(Integer, ForeignKey("assessments.id"), nullable=False, index=True)
    skill_id       = Column(String(100), nullable=False)
    skill_name     = Column(String(255))       # денормализовано для производительности
    display_name   = Column(String(255))       # денормализовано для производительности
    skill_type     = Column(String(50))        # hard | process | soft
    expected_level = Column(Integer)
    achieved_level = Column(Integer)           # фактически достигнутый уровень
    skill_score    = Column(Float)
    met_expected   = Column(Integer)
    total_expected = Column(Integer)
    met_next       = Column(Integer)
    coverage       = Column(Float)             # доля индикаторов с данными
    status         = Column(String(50))        # meets | below | low_data

    assessment = relationship("Assessment", back_populates="skills")

    __table_args__ = (
        UniqueConstraint("assessment_id", "skill_id", name="uq_assessment_skill"),
    )


class IndicatorValue(Base):
    """Значение индикатора в рамках оценки.

    data_source перенесён обратно для удобства запросов (допустимая
    денормализация: один JOIN экономит нагрузку при фильтрации по источнику).
    UNIQUE(assessment_id, indicator_id) исключает дублирование.
    """
    __tablename__ = "indicator_values"

    id            = Column(Integer, primary_key=True, index=True)
    assessment_id = Column(Integer, ForeignKey("assessments.id"), nullable=False, index=True)
    indicator_id  = Column(String(100), nullable=False)
    actual_value  = Column(JSONB)
    met           = Column(Boolean)
    reasoning     = Column(Text)
    evidence_refs = Column(JSONB)
    confidence    = Column(Float)
    data_source   = Column(String(100))   # денормализовано для удобства фильтрации

    assessment = relationship("Assessment", back_populates="indicator_values")

    __table_args__ = (
        UniqueConstraint("assessment_id", "indicator_id", name="uq_assessment_indicator"),
    )


class Artifact(Base):
    """Сырой текстовый артефакт, переданный LLM при анализе индикатора.

    Обеспечивает воспроизводимость: фиксирует точный текст, который LLM
    получила как контекст. Без этой таблицы reasoning в indicator_values
    нельзя верифицировать — неизвестно, на каких данных основан вывод.

    artifact_type — тип артефакта (llm_context, pr_description и т.п.).
    external_id   — indicator_id, для которого артефакт был подготовлен.
    """
    __tablename__ = "artifacts"

    id            = Column(Integer, primary_key=True, index=True)
    assessment_id = Column(Integer, ForeignKey("assessments.id"), nullable=False, index=True)
    artifact_type = Column(String(100))
    external_id   = Column(String(255))   # indicator_id
    content       = Column(Text)          # текст, переданный LLM
    metadata_     = Column("metadata", JSONB)
    retrieved_at  = Column(DateTime(timezone=True), default=_now)

    assessment = relationship("Assessment", back_populates="artifacts")


class AgentResult(Base):
    """Результат выполнения одного агента в рамках оценки."""
    __tablename__ = "agent_results"

    id                   = Column(Integer, primary_key=True, index=True)
    assessment_id        = Column(Integer, ForeignKey("assessments.id"), nullable=False, index=True)
    agent_name           = Column(String(100), nullable=False)
    execution_ms         = Column(Integer)
    indicators_produced  = Column(Integer)
    output               = Column(JSONB)
    created_at           = Column(DateTime(timezone=True), default=_now, nullable=False)

    assessment = relationship("Assessment", back_populates="agent_results")


# ── Блок 6: Системные таблицы ─────────────────────────────────────────────────

class AuditLog(Base):
    """Журнал действий пользователей и системных операций."""
    __tablename__ = "audit_log"

    id          = Column(Integer, primary_key=True, index=True)
    user_id     = Column(Integer, ForeignKey("users.id"), nullable=True)
    action      = Column(String(100), nullable=False)
    entity_type = Column(String(100))
    entity_id   = Column(Integer)
    details     = Column(JSONB)
    ip_address  = Column(String(45))
    created_at  = Column(DateTime(timezone=True), default=_now, nullable=False)


class Settings(Base):
    """Параметры модели оценки: MEETS_THRESHOLD, bonus_coefficient и др."""
    __tablename__ = "settings"

    id          = Column(Integer, primary_key=True, index=True)
    key         = Column(String(100), unique=True, nullable=False)
    value       = Column(Text, nullable=False)
    description = Column(Text)
    updated_at  = Column(DateTime(timezone=True), default=_now, onupdate=_now,
                         nullable=False)
