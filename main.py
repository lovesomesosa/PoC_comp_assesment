"""
main.py — оркестратор пайплайна оценки компетенций.

Режимы работы:
    python main.py                                          # старый пайплайн (скрипты)
    python main.py --use-agents                             # агентный пайплайн (режим rules)
    python main.py --use-agents --mode llm                  # агенты с LLM
    python main.py --use-agents --grade Junior              # оценка для Junior
    python main.py --use-agents --data-dir data/real        # реальные данные из GitHub
    python main.py --use-agents --mode llm --grade Middle --data-dir data/real # реальные данные из GitHub с LLM 


Поддерживаемые грейды: Junior, Middle, Senior, Lead
"""

import os
import subprocess
import sys
import asyncio
import argparse
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

ROOT = Path(__file__).parent

# ---- Пути для старого пайплайна ----
STEPS = [
    ("1/4", "Генерация синтетических данных", ROOT / "src" / "generate_synthetic_data.py"),
    ("2/4", "Сбор фактических индикаторов",   ROOT / "src" / "collect_data.py"),
    ("3/4", "Оценка компетенций",             ROOT / "src" / "evaluate.py"),
    ("4/4", "Генерация Markdown-отчёта",      ROOT / "src" / "generate_report.py"),
]


def run_legacy_pipeline():
    """Запуск старого скриптового пайплайна (без изменений)."""
    for label, name, script in STEPS:
        print(f"[{label}] {name}")
        print("-" * 40)
        proc = subprocess.run(
            [sys.executable, str(script)],
            cwd=str(ROOT),
            check=False,
        )
        if proc.returncode != 0:
            print(f"\n[ОШИБКА] Шаг '{name}' завершился с кодом {proc.returncode}.")
            print("Пайплайн прерван.")
            sys.exit(proc.returncode)
        print()


async def run_agent_pipeline(
    mode: str = "rules",
    grade: str = "Middle",
    data_dir: str | None = None,
    weights: dict | None = None,
    repo: str = "",
    author: str = "",
):
    """Запуск нового агентного пайплайна."""
    from src.utils import load_json, save_json
    from src.orchestrator import Orchestrator
    from src.importers import FixtureImporter

    synth_dir = ROOT / "data" / "synthetic"

    if data_dir:
        src_dir = ROOT / data_dir
        print(f"[Агентный пайплайн] Источник данных: {src_dir}")
        importer = FixtureImporter(src_dir)
    else:
        print("[Агентный пайплайн] Генерация синтетических данных...")
        subprocess.run(
            [sys.executable, str(ROOT / "src" / "generate_synthetic_data.py")],
            cwd=str(ROOT), check=True,
        )
        importer = FixtureImporter(synth_dir)

    etalon = load_json(str(ROOT / "config" / "etalon_full.json"))

    print(f"[Агентный пайплайн] Запуск оркестратора (грейд: {grade}, mode={mode}, weights={weights})...")
    orchestrator = Orchestrator(mode=mode)
    result = await orchestrator.run(importer, etalon, grade, weights=weights)

    # git_data берём из профиля результата (оркестратор сохраняет его туда)
    profile_obj = result.get("profile", {})
    git_meta = profile_obj.get("git_meta", {})

    evaluation = {
        "employee_id":    git_meta.get("author_id", "DEV-001"),
        "employee_name":  git_meta.get("author_name", "Разработчик"),
        "period":         {"start": git_meta.get("period_start", ""), "end": git_meta.get("period_end", "")},
        "expected_grade": grade,
        "overall_score":  result["overall_score"],
        "evaluated_at":   now_iso(),
        "formula":        "skill_score = min(wmet_with_data/weight_with_data + 0.5*wmet_next/weight_expected, 1.0)",
        "meets_threshold": result.get("meets_threshold", 0.7),
        "skills":         result["skills"],
        "block_scores":   result.get("block_scores", {}),
        "weights_used":   result.get("weights_used", {}),
    }
    save_json(str(ROOT / "data" / "actual_profiles" / "evaluation_result.json"), evaluation)

    employee_profile = {
        "_meta": {
            "employee_id":   git_meta.get("author_id", "DEV-001"),
            "employee_name": git_meta.get("author_name", "Разработчик"),
            "period":        {"start": git_meta.get("period_start", ""), "end": git_meta.get("period_end", "")},
            "expected_grade": grade,
            "etalon_used":   "config/etalon_full.json",
            "generated_at":  now_iso(),
        },
        "indicators":  profile_obj.get("indicators", {}),
        "llm_details": result.get("llm_details", {}),
    }
    save_json(str(ROOT / "data" / "actual_profiles" / "employee_profile.json"), employee_profile)

    print("[Агентный пайплайн] Генерация отчёта...")
    subprocess.run([sys.executable, str(ROOT / "src" / "generate_report.py")], cwd=str(ROOT), check=True)

    # Worker-to-DB: пайплайн сам пишет в историю, не перекладывая это на app.py
    try:
        from src.db import init_db, save_assessment
        init_db()
        save_assessment(
            evaluation,
            repo=repo or "synthetic",
            author=author or git_meta.get("author_id", "DEV-001"),
            mode=mode,
            llm_details=result.get("llm_details", {}),
        )
        print("[Агентный пайплайн] Результат записан в историю БД.")
    except Exception as _db_err:
        print(f"[Агентный пайплайн] Предупреждение: не удалось записать в БД: {_db_err}")

    print(f"\n[Агентный пайплайн] Интегральный балл: {result['overall_score']:.2f}")
    print("Файлы результатов:")
    print("  data/actual_profiles/employee_profile.json")
    print("  data/actual_profiles/evaluation_result.json")
    print("  data/reports/report.md")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--use-agents", action="store_true", help="Использовать агентную архитектуру")
    parser.add_argument("--mode", choices=["rules", "llm"], default="rules", help="Режим работы агентов (rules/llm)")
    parser.add_argument("--grade", choices=["Junior", "Middle", "Senior", "Lead"], default="Middle",
                        help="Грейд оцениваемого сотрудника")
    parser.add_argument("--data-dir", default=None,
                        help="Папка с реальными данными (data/real). По умолчанию генерируется синтетика.")
    parser.add_argument("--weight-hard",    type=float, default=1.0, help="Вес блока Hard Skills (default: 1.0)")
    parser.add_argument("--weight-process", type=float, default=1.0, help="Вес блока Process Skills (default: 1.0)")
    parser.add_argument("--weight-soft",    type=float, default=1.0, help="Вес блока Soft Skills (default: 1.0)")
    parser.add_argument("--repo",   default="", help="Репозиторий owner/repo (для записи в историю)")
    parser.add_argument("--author", default="", help="GitHub-логин автора (для записи в историю)")
    args = parser.parse_args()

    print("=" * 62)
    print("  Система оценки компетенций — Прототип v1.0")
    print("=" * 62)

    api_key = os.environ.get("OPENROUTER_API_KEY") or os.environ.get("OPENAI_API_KEY")
    if args.use_agents:
        src_label = f"data/{args.data_dir}" if args.data_dir else "synthetic"
        weights = {
            "hard":    args.weight_hard,
            "process": args.weight_process,
            "soft":    args.weight_soft,
        }
        print(f"  Режим: Агентный (mode={args.mode}, grade={args.grade}, data={src_label})")
        print(f"  Веса блоков: hard={weights['hard']}  process={weights['process']}  soft={weights['soft']}")
        if args.mode == "llm" and not api_key:
            print("  Предупреждение: выбран режим llm, но ключ API не задан. Будут использованы заглушки.")
        asyncio.run(run_agent_pipeline(
            args.mode, args.grade, args.data_dir,
            weights=weights, repo=args.repo, author=args.author,
        ))
    else:
        print("  Режим: Классический скриптовый пайплайн")
        if api_key:
            print(f"  LLM-режим: OpenRouter (модель: {os.environ.get('OPENROUTER_MODEL', 'openai/gpt-3.5-turbo')})")
        else:
            print("  LLM-режим: заглушка (ключ не задан)")
        run_legacy_pipeline()

    print("\n" + "=" * 62)
    print("  Пайплайн завершён успешно!")
    print("=" * 62)


def now_iso():
    from datetime import datetime, timezone
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


if __name__ == "__main__":
    main()
