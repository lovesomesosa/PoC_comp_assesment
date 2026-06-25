# -*- coding: utf-8 -*-
"""
Заполняет таблицы competencies и indicators из etalon_full.json.

Работает автономно — не требует запущенного backend и asyncpg.
Запуск: python scripts/seed_etalon_to_db.py [--db-url sqlite:///path/to/db]

По умолчанию: data/prototype.db (SQLite)
"""
import argparse
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).parent.parent
ETALON_PATH = ROOT / "config" / "etalon_full.json"
DEFAULT_DB = f"sqlite:///{ROOT / 'data' / 'prototype.db'}"

def _to_level_num(key: str) -> int:
    """Преобразует ключ уровня в порядковый номер. Поддерживает '1'-'4' и 'L1'-'L4'."""
    key = key.strip()
    if key.startswith("L"):
        key = key[1:]
    try:
        return int(key)
    except ValueError:
        return 0


def seed(db_url: str) -> None:
    import sqlalchemy as sa
    from sqlalchemy import (
        Boolean, Column, ForeignKey, Integer, String, Text,
        UniqueConstraint, create_engine,
    )
    from sqlalchemy.orm import DeclarativeBase, Session, relationship

    # Для SQLite используем JSON вместо JSONB
    is_postgres = db_url.startswith("postgresql")
    if is_postgres:
        from sqlalchemy.dialects.postgresql import JSONB
        JsonType = JSONB(astext_type=Text())
    else:
        from sqlalchemy import JSON
        JsonType = JSON()

    class Base(DeclarativeBase):
        pass

    class Competency(Base):
        __tablename__ = "competencies"
        id           = Column(Integer, primary_key=True)
        skill_id     = Column(String(100), unique=True, nullable=False, index=True)
        name         = Column(String(255), nullable=False)
        display_name = Column(String(255))
        type         = Column(String(50), nullable=False)
        max_level    = Column(Integer, nullable=False)
        indicators   = relationship("Indicator", back_populates="competency",
                                    cascade="all, delete-orphan")

    class Indicator(Base):
        __tablename__ = "indicators"
        id             = Column(Integer, primary_key=True)
        indicator_id   = Column(String(100), unique=True, nullable=False, index=True)
        competency_id  = Column(Integer, ForeignKey("competencies.id"),
                                nullable=False, index=True)
        level_key      = Column(String(50), nullable=False)
        level_num      = Column(Integer, nullable=False)
        description    = Column(Text)
        data_source    = Column(String(100), nullable=False)
        operator       = Column(String(10))
        threshold      = Column(JsonType)
        unit           = Column(String(50))
        critical       = Column(Boolean, default=False)
        llm_prompt     = Column(Text)
        artifacts_hint = Column(String(100))
        competency     = relationship("Competency", back_populates="indicators")

    engine = create_engine(db_url, echo=False)
    Base.metadata.create_all(engine)

    etalon = json.loads(ETALON_PATH.read_text(encoding="utf-8"))

    comp_added = ind_added = comp_skipped = 0

    with Session(engine) as session:
        for skill in etalon["skills"]:
            skill_id = skill["id"]

            comp_obj = session.query(Competency).filter_by(skill_id=skill_id).first()
            if comp_obj:
                comp_skipped += 1
            else:
                levels = skill.get("levels", {})
                max_level = max((_to_level_num(k) for k in levels), default=1)
                comp_obj = Competency(
                    skill_id=skill_id,
                    name=skill.get("name", skill_id),
                    display_name=skill.get("display_name") or skill.get("name", skill_id),
                    type=skill.get("type", "hard"),
                    max_level=max_level,
                )
                session.add(comp_obj)
                session.flush()
                comp_added += 1

            for level_key, level_data in skill.get("levels", {}).items():
                level_num = _to_level_num(level_key)
                for ind in level_data.get("indicators", []):
                    ind_id = ind["indicator_id"]
                    if session.query(Indicator).filter_by(indicator_id=ind_id).first():
                        continue

                    threshold = ind.get("threshold")
                    if isinstance(threshold, str):
                        threshold = {"true": True, "false": False}.get(
                            threshold.lower(), threshold
                        )

                    session.add(Indicator(
                        indicator_id=ind_id,
                        competency_id=comp_obj.id,
                        level_key=level_key,
                        level_num=level_num,
                        description=ind.get("description"),
                        data_source=ind.get("data_source", ""),
                        operator=ind.get("operator"),
                        threshold=threshold,
                        unit=ind.get("unit"),
                        critical=bool(ind.get("critical", False)),
                        llm_prompt=ind.get("llm_prompt"),
                        artifacts_hint=ind.get("artifacts_hint"),
                    ))
                    ind_added += 1

        session.commit()

    print(f"БД:                    {db_url}")
    print(f"Компетенций добавлено: {comp_added}  (уже существовало: {comp_skipped})")
    print(f"Индикаторов добавлено: {ind_added}")
    print("Готово.")


def main():
    parser = argparse.ArgumentParser(description="Seed etalon_full.json → БД")
    parser.add_argument(
        "--db-url", default=DEFAULT_DB,
        help=f"SQLAlchemy URL (по умолчанию: {DEFAULT_DB})",
    )
    args = parser.parse_args()
    seed(args.db_url)


if __name__ == "__main__":
    main()
