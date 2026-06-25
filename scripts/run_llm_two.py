"""
Запуск двух LLM-оценок (dubusster + aminalaee) с приоритетом Hard Skills
и сохранение в SQLite-историю.

Веса: hard=2.0, process=1.0, soft=0.5
"""
import json
import subprocess
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.stderr.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

from src.db import save_assessment

WEIGHT_HARD    = "2.0"
WEIGHT_PROCESS = "1.0"
WEIGHT_SOFT    = "0.5"
MODE           = "llm"

DEVELOPERS = [
    {"author": "dubusster",  "repo": "igorbenav/fastcrud",   "grade": "Middle",
     "data_dir": "data/developers/dubusster"},
    {"author": "aminalaee",  "repo": "encode/starlette",     "grade": "Middle",
     "data_dir": "data/developers/aminalaee"},
]

EVAL_PATH    = ROOT / "data" / "actual_profiles" / "evaluation_result.json"
PROFILE_PATH = ROOT / "data" / "actual_profiles" / "employee_profile.json"


def run_one(dev: dict) -> bool:
    author = dev["author"]
    print(f"\n{'='*60}")
    print(f"  Оценка: {author}  ({dev['repo']})  грейд: {dev['grade']}")
    print(f"  Режим: {MODE}  |  Веса: hard={WEIGHT_HARD}, process={WEIGHT_PROCESS}, soft={WEIGHT_SOFT}")
    print(f"{'='*60}")

    cmd = [
        sys.executable, "-u", "main.py", "--use-agents",
        "--mode",           MODE,
        "--grade",          dev["grade"],
        "--data-dir",       dev["data_dir"],
        "--weight-hard",    WEIGHT_HARD,
        "--weight-process", WEIGHT_PROCESS,
        "--weight-soft",    WEIGHT_SOFT,
    ]

    # Захватываем вывод и сразу выводим построчно — обходим буферизацию
    proc = subprocess.Popen(
        cmd, cwd=str(ROOT),
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        encoding="utf-8", errors="replace",
    )
    for line in proc.stdout:
        print(line, end="", flush=True)
    proc.wait()
    result = proc

    if result.returncode != 0:
        print(f"[ОШИБКА] Пайплайн для {author} завершился с кодом {result.returncode}")
        return False

    # Читаем только что записанные файлы результатов
    if not EVAL_PATH.exists():
        print(f"[ОШИБКА] evaluation_result.json не найден после пайплайна")
        return False

    eval_data   = json.loads(EVAL_PATH.read_text(encoding="utf-8"))
    llm_details = {}
    if PROFILE_PATH.exists():
        llm_details = json.loads(
            PROFILE_PATH.read_text(encoding="utf-8")
        ).get("llm_details", {})

    save_assessment(
        eval_data,
        repo=dev["repo"],
        author=author,
        mode=MODE,
        llm_details=llm_details,
    )

    score = eval_data.get("overall_score", 0)
    bs    = eval_data.get("block_scores", {})
    wu    = eval_data.get("weights_used", {})
    print(f"\n  ✓  Сохранено в БД")
    print(f"     Интегральный балл : {score:.2f}")
    print(f"     Блоки            : hard={bs.get('hard','?')}%  "
          f"process={bs.get('process','?')}%  soft={bs.get('soft','?')}%")
    print(f"     Веса (применены) : {wu}")
    return True


def main():
    print("\nЗапуск LLM-оценок с приоритетом Hard Skills")
    print(f"Веса: hard={WEIGHT_HARD} : process={WEIGHT_PROCESS} : soft={WEIGHT_SOFT}")

    results = {}
    for dev in DEVELOPERS:
        ok = run_one(dev)
        results[dev["author"]] = "OK" if ok else "FAIL"

    print(f"\n{'='*60}")
    print("  Итог:")
    for author, status in results.items():
        print(f"    {author}: {status}")

    # Финальный дамп БД
    from src.db import get_all_assessments
    rows = get_all_assessments()
    print(f"\n  Записей в БД: {len(rows)}")
    print(f"  {'ID':<4}  {'Автор':<12}  {'Балл':<6}  {'Режим':<6}  {'Грейд':<8}  Дата")
    print(f"  {'-'*60}")
    for r in rows[:15]:
        print(
            f"  {r['id']:<4}  {r['author']:<12}  "
            f"{r['overall_score']:<6.1f}  {r['mode']:<6}  "
            f"{r['grade']:<8}  {r['created_at'][:19]}"
        )
    print(f"{'='*60}\n")


if __name__ == "__main__":
    main()
