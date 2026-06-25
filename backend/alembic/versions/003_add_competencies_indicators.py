"""Add competencies and indicators tables — normalized etalon storage.

Revision ID: 003
Revises: 002
Create Date: 2026-05-25 00:00:00.000000
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "003"
down_revision: Union[str, None] = "002"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # ── competencies: нормализация skills[] из etalon_full.json ──────────────
    op.create_table(
        "competencies",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("skill_id", sa.String(length=100), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("display_name", sa.String(length=255), nullable=True),
        sa.Column("type", sa.String(length=50), nullable=False),
        sa.Column("max_level", sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("skill_id"),
    )
    op.create_index("ix_competencies_id", "competencies", ["id"])
    op.create_index("ix_competencies_skill_id", "competencies", ["skill_id"])

    # ── indicators: нормализация indicators[] внутри уровней компетенции ─────
    op.create_table(
        "indicators",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("indicator_id", sa.String(length=100), nullable=False),
        sa.Column("competency_id", sa.Integer(), nullable=False),
        sa.Column("level_key", sa.String(length=50), nullable=False),
        sa.Column("level_num", sa.Integer(), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("data_source", sa.String(length=100), nullable=False),
        sa.Column("operator", sa.String(length=10), nullable=True),
        sa.Column("threshold", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("unit", sa.String(length=50), nullable=True),
        sa.Column("critical", sa.Boolean(), nullable=True, server_default="false"),
        sa.Column("llm_prompt", sa.Text(), nullable=True),
        sa.Column("artifacts_hint", sa.String(length=100), nullable=True),
        sa.ForeignKeyConstraint(["competency_id"], ["competencies.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("indicator_id"),
    )
    op.create_index("ix_indicators_id", "indicators", ["id"])
    op.create_index("ix_indicators_indicator_id", "indicators", ["indicator_id"])
    op.create_index("ix_indicators_competency_id", "indicators", ["competency_id"])


def downgrade() -> None:
    op.drop_table("indicators")
    op.drop_table("competencies")
