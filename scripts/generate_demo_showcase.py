"""
generate_demo_showcase.py — строит «образцовый» индикаторный профиль для презентационных
скриншотов (диплом, демо).

Не подделывает алгоритм оценки: использует настоящий orchestrator.evaluate_all() и
evaluate_skill() из src/evaluate.py. Подделывает только ВХОДНЫЕ данные — значения
индикаторов подбираются так, чтобы условный «сильный Senior» выполнял почти все
индикаторы своего уровня (с редкими, специально оставленными провалами по weight,
чтобы радар не был идеальной окружностью).

Запуск:
    python scripts/generate_demo_showcase.py --grade Senior
"""

import argparse
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

from src.utils import save_json, now_iso  # noqa: E402
from src.orchestrator import evaluate_all  # noqa: E402

RNG = random.Random(2024)


def value_for(op: str, threshold) -> object:
    """Значение, которое ГАРАНТИРОВАННО проходит проверку check_indicator()."""
    if isinstance(threshold, bool):
        return threshold
    if isinstance(threshold, str):
        return threshold
    t = float(threshold)
    if op in (">", "<"):
        eps = abs(t) * 0.15 if t != 0 else 1.0
        return t + eps if op == ">" else t - eps
    return t  # >=, <=, ==, = — точное значение порога проходит


def value_against(op: str, threshold) -> object:
    """Значение, которое ГАРАНТИРОВАННО проваливает проверку check_indicator()."""
    if isinstance(threshold, bool):
        return not threshold
    if isinstance(threshold, str):
        return f"__demo_mismatch__{threshold}"
    t = float(threshold)
    delta = abs(t) * 0.35 if t != 0 else 1.0
    if op in (">=", ">"):
        return t - delta
    if op in ("<=", "<"):
        return t + delta
    return t + delta  # ==, =


def _level_num(key: str) -> int:
    named = {"Junior": 1, "Middle": 2, "Senior": 3}
    if key in named:
        return named[key]
    try:
        return int(key)
    except ValueError:
        return 0


def _expected_key(levels: dict, expected_num: int):
    for key in levels:
        if _level_num(key) == expected_num:
            return key
    return None


def build_indicators(etalon: dict, grade: str) -> dict:
    """
    Для каждого навыка эталона удовлетворяет почти все индикаторы ожидаемого уровня
    (изредка — 0 или 1 специально проваленный индикатор по весу, чтобы итоговый
    радар выглядел как профиль сильного, но живого специалиста, а не идеальный круг).
    Дополнительно удовлетворяет часть индикаторов следующего уровня (бонус).
    """
    indicators: dict = {}

    for skill in etalon["skills"]:
        expected_num = skill.get("expected_min_level", {}).get(grade)
        if expected_num is None:
            continue
        levels = skill.get("levels", {})
        expected_key = _expected_key(levels, expected_num)
        if expected_key is None:
            continue

        expected_inds = levels[expected_key].get("indicators", [])
        n = len(expected_inds)

        # Изредка проваливаем максимум 1 индикатор (только если их >= 4,
        # чтобы это не утянуло skill_score ниже порога meets=0.70).
        fail_idx = -1
        if n >= 4 and RNG.random() < 0.35:
            fail_idx = RNG.randrange(n)

        for i, ind in enumerate(expected_inds):
            op, th = ind["operator"], ind["threshold"]
            indicators[ind["indicator_id"]] = (
                value_against(op, th) if i == fail_idx else value_for(op, th)
            )

        # Бонус следующего уровня — выполняем у ~60% навыков (демонстрирует
        # «превышение ожиданий» без того, чтобы все 29 навыков били потолок 1.0).
        next_key = None
        sorted_keys = sorted(levels.keys(), key=_level_num)
        try:
            idx = sorted_keys.index(expected_key)
            if idx + 1 < len(sorted_keys):
                next_key = sorted_keys[idx + 1]
        except ValueError:
            pass

        if next_key and RNG.random() < 0.6:
            for ind in levels[next_key].get("indicators", []):
                indicators[ind["indicator_id"]] = value_for(ind["operator"], ind["threshold"])

    return indicators


def _weight_of(ind: dict) -> float:
    return float(ind.get("weight", 2.0 if ind.get("critical") else 1.0))


def build_indicators_for_targets(etalon: dict, grade: str, skill_targets: dict) -> dict:
    """
    Строит indicators так, чтобы взвешенная доля выполненных индикаторов
    ожидаемого уровня каждого навыка была близка к skill_targets[skill_id]
    (число 0..1). Все ожидаемые индикаторы получают значение (присутствуют) —
    непройденные помечаются как «есть данные, но не выполнен» (status=below),
    а не как «нет данных» (low_data) — это именно «частично выполненная
    компетенция», а не «недостаточно данных».
    """
    indicators: dict = {}
    for skill in etalon["skills"]:
        sid = skill["id"]
        if sid not in skill_targets:
            continue
        expected_num = skill["expected_min_level"][grade]
        levels = skill.get("levels", {})
        expected_key = _expected_key(levels, expected_num)
        expected_inds = levels.get(expected_key, {}).get("indicators", []) if expected_key else []
        if not expected_inds:
            continue

        weights  = [_weight_of(ind) for ind in expected_inds]
        total_w  = sum(weights)
        target_w = skill_targets[sid] * total_w
        tolerance = total_w * 0.05

        order = list(range(len(expected_inds)))
        RNG.shuffle(order)
        met_set, acc = set(), 0.0
        for i in order:
            if acc + weights[i] <= target_w + tolerance:
                met_set.add(i)
                acc += weights[i]

        for i, ind in enumerate(expected_inds):
            op, th = ind["operator"], ind["threshold"]
            indicators[ind["indicator_id"]] = (
                value_for(op, th) if i in met_set else value_against(op, th)
            )
    return indicators


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--grade", default="Senior", choices=["Junior", "Middle", "Senior", "Lead"])
    parser.add_argument("--target-score", type=float, default=None,
                        help="Целевой overall_score (0-100). Если задан, подбирает fail_ratio.")
    args = parser.parse_args()

    etalon = json.loads((ROOT / "config" / "etalon_full.json").read_text(encoding="utf-8"))

    if args.target_score is not None:
        # Целевой балл с реалистичным разбросом: часть навыков «below»
        # (компетенция не полностью выполнена), часть — близко к 1.0.
        target_frac = args.target_score / 100
        applicable = [
            s["id"] for s in etalon["skills"]
            if s.get("expected_min_level", {}).get(args.grade) is not None
        ]
        rng_targets = random.Random(7)
        z_scores = [rng_targets.gauss(0, 1) for _ in applicable]
        std = 0.20

        mean = target_frac
        indicators, result = None, None
        for _ in range(12):
            skill_targets = {
                sid: min(max(mean + z * std, 0.20), 1.0)
                for sid, z in zip(applicable, z_scores)
            }
            RNG.seed(2024)
            indicators = build_indicators_for_targets(etalon, args.grade, skill_targets)
            result = evaluate_all(etalon, indicators, args.grade)
            actual_frac = result["overall_score"] / 100
            diff = target_frac - actual_frac
            if abs(diff) < 0.006:
                break
            mean += diff * 0.9
    else:
        indicators = build_indicators(etalon, args.grade)
        result = evaluate_all(etalon, indicators, args.grade)

        # Гарантия отсутствия «провалов»: если какой-то навык всё же below/low_data,
        # пересчитываем его с полностью удовлетворёнными индикаторами (без провала).
        retry_needed = any(s["status"] != "meets" for s in result["skills"].values())
        if retry_needed:
            for skill in etalon["skills"]:
                expected_num = skill.get("expected_min_level", {}).get(args.grade)
                if expected_num is None:
                    continue
                expected_key = _expected_key(skill.get("levels", {}), expected_num)
                if expected_key is None:
                    continue
                sid = skill["id"]
                if result["skills"].get(sid, {}).get("status") != "meets":
                    for ind in skill["levels"][expected_key].get("indicators", []):
                        indicators[ind["indicator_id"]] = value_for(ind["operator"], ind["threshold"])
            result = evaluate_all(etalon, indicators, args.grade)

    evaluation = {
        "employee_id":    "DEV-SHOWCASE-001",
        "employee_name":  "Орлова Светлана",
        "period":         {"start": "2025-09-01", "end": "2025-11-30"},
        "expected_grade": args.grade,
        "overall_score":  result["overall_score"],
        "evaluated_at":   now_iso(),
        "formula":        "skill_score = min(wmet_with_data/weight_with_data + 0.5*wmet_next/weight_expected, 1.0)",
        "meets_threshold": result["meets_threshold"],
        "skills":          result["skills"],
        "block_scores":    result["block_scores"],
        "weights_used":    result["weights_used"],
    }
    save_json(str(ROOT / "data" / "actual_profiles" / "evaluation_result.json"), evaluation)

    employee_profile = {
        "_meta": {
            "employee_id":    "DEV-SHOWCASE-001",
            "employee_name":  "Орлова Светлана",
            "period":         {"start": "2025-09-01", "end": "2025-11-30"},
            "expected_grade": args.grade,
            "etalon_used":    "config/etalon_full.json",
            "generated_at":   now_iso(),
        },
        "indicators":  indicators,
        "llm_details": {},
    }
    save_json(str(ROOT / "data" / "actual_profiles" / "employee_profile.json"), employee_profile)

    meets = sum(1 for s in result["skills"].values() if s["status"] == "meets")
    print(f"overall_score = {result['overall_score']}  (meets {meets}/{len(result['skills'])})")
    print(f"block_scores  = {result['block_scores']}")
    for sid, s in sorted(result["skills"].items(), key=lambda kv: kv[1]["skill_score"]):
        print(f"  {s['skill_score']:.2f}  {s['status']:8s}  {s['display_name']}")


if __name__ == "__main__":
    main()
