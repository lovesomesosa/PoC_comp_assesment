# -*- coding: utf-8 -*-
"""src/db.py — SQLite-хранилище истории оценок."""

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "data" / "assessments.db"


def get_conn() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS assessments (
                id                INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at        TEXT    NOT NULL,
                employee_name     TEXT,
                author            TEXT,
                repo              TEXT,
                grade             TEXT,
                mode              TEXT,
                overall_score     REAL,
                meets_count       INTEGER,
                total_skills      INTEGER,
                hard_avg          REAL,
                process_avg       REAL,
                soft_avg          REAL,
                skills_json       TEXT,
                llm_json          TEXT,
                block_scores_json TEXT,
                weights_json      TEXT
            )
        """)
        for col in ("llm_json TEXT", "block_scores_json TEXT", "weights_json TEXT"):
            try:
                conn.execute(f"ALTER TABLE assessments ADD COLUMN {col}")
            except Exception:
                pass
        conn.commit()


def save_assessment(data: dict, repo: str, author: str, mode: str,
                    llm_details: dict | None = None):
    init_db()
    skills = data.get("skills", {})
    hard  = [s for s in skills.values() if s["type"] == "hard"]
    proc  = [s for s in skills.values() if s["type"] == "process"]
    soft  = [s for s in skills.values() if s["type"] == "soft"]

    hard_avg = sum(s["skill_score"] for s in hard) / len(hard) * 100 if hard else 0
    proc_avg = sum(s["skill_score"] for s in proc) / len(proc) * 100 if proc else 0
    soft_avg = sum(s["skill_score"] for s in soft) / len(soft) * 100 if soft else 0
    meets    = sum(1 for s in skills.values() if s["status"] == "meets")

    block_scores = data.get("block_scores", {})
    weights_used = data.get("weights_used", {})

    with get_conn() as conn:
        conn.execute("""
            INSERT INTO assessments
              (created_at, employee_name, author, repo, grade, mode,
               overall_score, meets_count, total_skills,
               hard_avg, process_avg, soft_avg, skills_json, llm_json,
               block_scores_json, weights_json)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """, (
            datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            data.get("employee_name", author),
            author,
            repo,
            data.get("expected_grade", ""),
            mode,
            data.get("overall_score", 0),
            meets,
            len(skills),
            round(hard_avg, 2),
            round(proc_avg, 2),
            round(soft_avg, 2),
            json.dumps(skills, ensure_ascii=False),
            json.dumps(llm_details or {}, ensure_ascii=False),
            json.dumps(block_scores, ensure_ascii=False),
            json.dumps(weights_used, ensure_ascii=False),
        ))
        conn.commit()


def get_all_assessments() -> list[dict]:
    init_db()
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM assessments ORDER BY created_at DESC"
        ).fetchall()
    result = []
    for r in rows:
        d = dict(r)
        _json_col_map = {
            "skills_json":       "skills",
            "llm_json":          "llm",
            "block_scores_json": "block_scores",
            "weights_json":      "weights_used",
        }
        for json_col, key in _json_col_map.items():
            raw = d.get(json_col)
            d[key] = json.loads(raw) if raw else {}
        result.append(d)
    return result


def get_authors() -> list[str]:
    init_db()
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT DISTINCT author FROM assessments ORDER BY author"
        ).fetchall()
    return [r["author"] for r in rows]


def get_history_for_author(author: str) -> list[dict]:
    init_db()
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM assessments WHERE author=? ORDER BY created_at ASC",
            (author,),
        ).fetchall()
    result = []
    for r in rows:
        d = dict(r)
        _json_col_map = {
            "skills_json":       "skills",
            "llm_json":          "llm",
            "block_scores_json": "block_scores",
            "weights_json":      "weights_used",
        }
        for json_col, key in _json_col_map.items():
            raw = d.get(json_col)
            d[key] = json.loads(raw) if raw else {}
        result.append(d)
    return result
