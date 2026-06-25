"""Extend schema: developer_profiles, import_jobs, competency_levels;
alter etalon_versions, competencies, assessments, assessment_skills,
indicator_values; rebuild competency_grade_levels.

Revision ID: 004
Revises: 003
Create Date: 2026-06-03 00:00:00.000000
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "004"
down_revision: Union[str, None] = "003"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # ── 1. developer_profiles ─────────────────────────────────────────────────
    op.create_table(
        "developer_profiles",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("github_login", sa.String(length=100), nullable=True),
        sa.Column("default_repo", sa.String(length=255), nullable=True),
        sa.Column("last_imported_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id"),
    )
    op.create_index("ix_developer_profiles_id", "developer_profiles", ["id"])

    # ── 2. import_jobs ────────────────────────────────────────────────────────
    op.create_table(
        "import_jobs",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("data_source_id", sa.Integer(), nullable=True),
        sa.Column("repo", sa.String(length=255), nullable=True),
        sa.Column("author_login", sa.String(length=100), nullable=True),
        sa.Column("status", sa.String(length=50), nullable=False, server_default="pending"),
        sa.Column("data_dir", sa.String(length=500), nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False,
                  server_default=sa.text("NOW()")),
        sa.ForeignKeyConstraint(["data_source_id"], ["data_sources.id"]),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_import_jobs_id", "import_jobs", ["id"])
    op.create_index("ix_import_jobs_user_id", "import_jobs", ["user_id"])

    # ── 3. competency_levels ──────────────────────────────────────────────────
    op.create_table(
        "competency_levels",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("competency_id", sa.Integer(), nullable=False),
        sa.Column("level_num", sa.Integer(), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("detection", sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(["competency_id"], ["competencies.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("competency_id", "level_num", name="uq_competency_level"),
    )
    op.create_index("ix_competency_levels_id", "competency_levels", ["id"])
    op.create_index("ix_competency_levels_competency_id", "competency_levels", ["competency_id"])

    # ── 4. etalon_versions: убрать skills JSONB, добавить description ─────────
    op.drop_column("etalon_versions", "skills")
    op.add_column(
        "etalon_versions",
        sa.Column("description", sa.Text(), nullable=True),
    )

    # ── 5. competencies: добавить etalon_version_id FK ────────────────────────
    op.add_column(
        "competencies",
        sa.Column("etalon_version_id", sa.Integer(), nullable=True),
    )
    op.create_foreign_key(
        "fk_competencies_etalon_version",
        "competencies", "etalon_versions",
        ["etalon_version_id"], ["id"],
    )

    # ── 6. assessments: import_job_id FK + expected_grade ─────────────────────
    op.add_column(
        "assessments",
        sa.Column("import_job_id", sa.Integer(), nullable=True),
    )
    op.create_foreign_key(
        "fk_assessments_import_job",
        "assessments", "import_jobs",
        ["import_job_id"], ["id"],
    )
    op.add_column(
        "assessments",
        sa.Column("expected_grade", sa.String(length=50), nullable=True),
    )

    # ── 7. assessment_skills: achieved_level, coverage, unique constraint ─────
    op.add_column(
        "assessment_skills",
        sa.Column("achieved_level", sa.Integer(), nullable=True),
    )
    op.add_column(
        "assessment_skills",
        sa.Column("coverage", sa.Float(), nullable=True),
    )
    op.create_unique_constraint(
        "uq_assessment_skill", "assessment_skills", ["assessment_id", "skill_id"]
    )

    # ── 8. indicator_values: data_source обратно + unique constraint ──────────
    # (был удалён в 002 как 3НФ-нарушение; возвращён как допустимая денормализация
    #  для удобства фильтрации по источнику без JOIN с indicators)
    op.add_column(
        "indicator_values",
        sa.Column("data_source", sa.String(length=100), nullable=True),
    )
    op.create_unique_constraint(
        "uq_assessment_indicator", "indicator_values", ["assessment_id", "indicator_id"]
    )

    # ── 9. competency_grade_levels: перестроить под FK к competencies ─────────
    # 002 создал таблицу со skill_id (String) + etalon_version_id FK.
    # Модель теперь использует competency_id (Integer FK) + UNIQUE(competency_id, grade).
    op.drop_table("competency_grade_levels")
    op.create_table(
        "competency_grade_levels",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("competency_id", sa.Integer(), nullable=False),
        sa.Column("grade", sa.String(length=50), nullable=False),
        sa.Column("expected_level_num", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["competency_id"], ["competencies.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("competency_id", "grade", name="uq_competency_grade"),
    )
    op.create_index("ix_competency_grade_levels_id", "competency_grade_levels", ["id"])
    op.create_index(
        "ix_competency_grade_levels_competency_id",
        "competency_grade_levels", ["competency_id"],
    )


def downgrade() -> None:
    # competency_grade_levels → обратно к старой схеме (002)
    op.drop_table("competency_grade_levels")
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

    op.drop_constraint("uq_assessment_indicator", "indicator_values", type_="unique")
    op.drop_column("indicator_values", "data_source")

    op.drop_constraint("uq_assessment_skill", "assessment_skills", type_="unique")
    op.drop_column("assessment_skills", "coverage")
    op.drop_column("assessment_skills", "achieved_level")

    op.drop_constraint("fk_assessments_import_job", "assessments", type_="foreignkey")
    op.drop_column("assessments", "expected_grade")
    op.drop_column("assessments", "import_job_id")

    op.drop_constraint("fk_competencies_etalon_version", "competencies", type_="foreignkey")
    op.drop_column("competencies", "etalon_version_id")

    op.drop_column("etalon_versions", "description")
    op.add_column(
        "etalon_versions",
        sa.Column(
            "skills",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=True,
        ),
    )

    op.drop_table("competency_levels")
    op.drop_table("import_jobs")
    op.drop_table("developer_profiles")
