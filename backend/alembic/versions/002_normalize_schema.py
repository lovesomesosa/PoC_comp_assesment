"""Normalize schema: add competency_grade_levels, task_comments, data_sources,
agent_results, settings; drop indicator_values.data_source (3NF fix).

Revision ID: 002
Revises: 001
Create Date: 2026-05-24 00:00:00.000000
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "002"
down_revision: Union[str, None] = "001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # ── 3НФ: убираем data_source из indicator_values ──────────────────────────
    # data_source транзитивно зависит от indicator_id → indicators.data_source
    op.drop_column("indicator_values", "data_source")

    # ── competency_grade_levels: нормализация expected_levels JSONB ───────────
    # Заменяет хранение {Junior:2, Middle:3, ...} внутри JSONB-блоба
    op.create_table(
        "competency_grade_levels",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("etalon_version_id", sa.Integer(), nullable=False),
        sa.Column("skill_id", sa.String(length=100), nullable=False),
        sa.Column("grade", sa.String(length=50), nullable=False),
        sa.Column("expected_level_num", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["etalon_version_id"], ["etalon_versions.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_competency_grade_levels_id", "competency_grade_levels", ["id"])
    op.create_index(
        "ix_competency_grade_levels_version_skill",
        "competency_grade_levels",
        ["etalon_version_id", "skill_id"],
    )

    # ── data_sources: реестр подключённых источников Git и BPM ───────────────
    op.create_table(
        "data_sources",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("type", sa.String(length=50), nullable=False),   # git | bpm
        sa.Column("config", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default="true"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_data_sources_id", "data_sources", ["id"])

    # Seed default sources
    op.execute("INSERT INTO data_sources (id, name, type, is_active) VALUES (1, 'GitHub', 'git', true)")
    op.execute("INSERT INTO data_sources (id, name, type, is_active) VALUES (2, 'BPM', 'bpm', true)")
    op.execute("SELECT setval(pg_get_serial_sequence('data_sources', 'id'), 2, true)")

    # ── task_comments: нормализация tasks.comments JSONB ─────────────────────
    # Текстовые комментарии к BPM-задачам — артефакты для LLM-оценки soft skills
    op.create_table(
        "task_comments",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("task_external_id", sa.String(length=255), nullable=False),
        sa.Column("source_id", sa.Integer(), nullable=True),
        sa.Column("author_id", sa.Integer(), nullable=True),
        sa.Column("body", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["author_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["source_id"], ["data_sources.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_task_comments_id", "task_comments", ["id"])
    op.create_index("ix_task_comments_task_id", "task_comments", ["task_external_id"])

    # ── agent_results: результаты работы агентов по оценке ───────────────────
    op.create_table(
        "agent_results",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("assessment_id", sa.Integer(), nullable=False),
        sa.Column("agent_name", sa.String(length=100), nullable=False),
        sa.Column("execution_ms", sa.Integer(), nullable=True),
        sa.Column("indicators_produced", sa.Integer(), nullable=True),
        sa.Column("output", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["assessment_id"], ["assessments.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_agent_results_id", "agent_results", ["id"])
    op.create_index("ix_agent_results_assessment_id", "agent_results", ["assessment_id"])

    # ── settings: параметры модели ────────────────────────────────────────────
    op.create_table(
        "settings",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("key", sa.String(length=100), nullable=False),
        sa.Column("value", sa.Text(), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("key"),
    )
    op.create_index("ix_settings_id", "settings", ["id"])

    # Seed default model parameters
    op.execute("""
        INSERT INTO settings (key, value, description, updated_at) VALUES
        ('meets_threshold', '0.7', 'Минимальный skill_score для статуса meets', NOW()),
        ('min_coverage', '0.3', 'Минимальная доля индикаторов с данными для вынесения оценки', NOW()),
        ('llm_model', 'openai/gpt-4o-mini', 'Модель LLM через OpenRouter', NOW())
    """)


def downgrade() -> None:
    op.drop_table("settings")
    op.drop_table("agent_results")
    op.drop_table("task_comments")
    op.drop_table("data_sources")
    op.drop_table("competency_grade_levels")
    op.add_column(
        "indicator_values",
        sa.Column("data_source", sa.String(length=100), nullable=True),
    )
