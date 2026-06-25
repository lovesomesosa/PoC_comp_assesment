"""
evaluate.py — вычисляет skill_score по непрерывной формуле и интегральный балл.

Взвешенная формула оценки навыка:
    skill_score = min( wmet_with_data/weight_with_data + 0.5*wmet_next/weight_expected , 1.0 )

    wmet_with_data   — взвешенная сумма выполненных индикаторов (среди измеренных)
    weight_with_data — сумма весов измеренных индикаторов (знаменатель основы)
    wmet_next        — взвешенная сумма выполненных индикаторов СЛЕДУЮЩЕГО уровня (бонус)
    weight_expected  — сумма весов всех ожидаемых индикаторов (знаменатель бонуса)

    Вес индикатора: явное поле weight в эталоне; если не задано — 2.0 для critical, 1.0 иначе.
    Критические индикаторы (critical: true) влияют на результат вдвое сильнее рядовых.

    Два знаменателя обоснованы: основная часть считается только по измеренному,
    бонус нормализуется по полному весу уровня — иначе при малом weight_with_data
    бонус искусственно завышает score.

Обоснование исключения None из знаменателя:
    Отсутствие значения индикатора (None) означает отсутствие артефакта в источнике
    данных — а не отсутствие навыка у разработчика. Например, разработчик,
    не касавшийся Dockerfile в данном репозитории, мог активно использовать Docker
    в других проектах. Включение таких индикаторов в знаменатель со значением False
    несправедливо штрафует за ограничения источника данных, а не за реальный уровень
    компетенции. Поэтому знаменатель включает только индикаторы, для которых
    фактическое значение было извлечено из источника.

Покрытие (coverage):
    coverage = total_with_data / total_expected
    Показывает, какая доля индикаторов была подкреплена реальными данными.
    При coverage < MIN_COVERAGE статус устанавливается в "low_data" —
    балл недостаточно обоснован данными для вынесения оценочного суждения.

Статус навыка:
    "meets"    — coverage >= MIN_COVERAGE и skill_score >= MEETS_THRESHOLD (0.7)
    "below"    — coverage >= MIN_COVERAGE и skill_score <  MEETS_THRESHOLD
    "low_data" — coverage <  MIN_COVERAGE (недостаточно данных для оценки)

Интегральный балл (0–100):
    overall_score = mean(skill_score_i for skills with coverage >= MIN_COVERAGE) * 100
    Навыки со статусом "low_data" исключаются из интегрального расчёта.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

from src.utils import load_json, save_json, now_iso  # noqa: E402

# ─── Пути ─────────────────────────────────────────────────────────────────────
ETALON_PATH  = ROOT / "config" / "etalon_prototype.json"
PROFILE_PATH = ROOT / "data" / "actual_profiles" / "employee_profile.json"
RESULT_PATH  = ROOT / "data" / "actual_profiles" / "evaluation_result.json"

# Порог для статуса "meets": skill_score >= 0.7
MEETS_THRESHOLD = 0.7

# Минимальная доля индикаторов с данными для вынесения оценки.
# Если coverage < MIN_COVERAGE — статус "low_data", навык не входит в интегральный балл.
MIN_COVERAGE = 0.35


# ─── Вспомогательные функции ──────────────────────────────────────────────────

def _level_num(key: str) -> int:
    """
    Конвертирует ключ уровня в числовое значение для сортировки и сравнения.

    Поддерживает два формата ключей:
        Числовые: "2", "3", "4" → 2, 3, 4
        Именованные: "Junior" → 1, "Middle" → 2, "Senior" → 3
    """
    named = {"Junior": 1, "Middle": 2, "Senior": 3}
    if key in named:
        return named[key]
    try:
        return int(key)
    except ValueError:
        return 0


def get_expected_key(levels: dict, expected_num: int) -> str | None:
    """
    Находит ключ уровня в словаре levels, чей числовой номер равен expected_num.

    Примеры:
        get_expected_key({"2": ..., "3": ...}, 3)          → "3"
        get_expected_key({"Junior": ..., "Middle": ...}, 2) → "Middle"
    """
    for key in levels:
        if _level_num(key) == expected_num:
            return key
    return None


def get_next_key(levels: dict, current_key: str) -> str | None:
    """
    Возвращает ключ уровня, следующего по числовому порядку за current_key.
    Если такого уровня нет в эталоне — возвращает None.
    """
    sorted_keys = sorted(levels.keys(), key=_level_num)
    try:
        idx = sorted_keys.index(current_key)
    except ValueError:
        return None
    return sorted_keys[idx + 1] if idx + 1 < len(sorted_keys) else None


def check_indicator(indicator: dict, actual_indicators: dict) -> bool:
    """
    Проверяет, выполнен ли индикатор: сравнивает фактическое значение с порогом.

    Порядок обработки типов:
        1. bool  → прямое сравнение (bool — подкласс int, поэтому проверяем первым)
        2. str   → строковое сравнение (для hr_interview: "yes"/"no")
        3. число → float-сравнение с поддержкой операторов ≥, ≤, <, >, ==

    Если indicator_id отсутствует в actual_indicators → False.
    """
    ind_id = indicator["indicator_id"]
    operator = indicator["operator"]
    threshold = indicator["threshold"]

    actual = actual_indicators.get(ind_id)
    if actual is None:
        return False

    # bool-порог: True/False из JSON — прямое сравнение, без числовой конвертации
    if isinstance(threshold, bool):
        return bool(actual) == threshold

    # str-порог: например, "yes" для HR-индикаторов
    if isinstance(threshold, str):
        return str(actual) == threshold

    # Числовой порог: все остальные случаи (int, float)
    try:
        a = float(actual)
        t = float(threshold)
    except (ValueError, TypeError):
        # Если конвертация невозможна — fallback на прямое сравнение
        return actual == threshold

    if operator in ("==", "="):
        return a == t
    elif operator in (">=", "≥"):
        return a >= t
    elif operator in ("<=", "≤"):
        return a <= t
    elif operator == ">":
        return a > t
    elif operator == "<":
        return a < t

    return False


# ─── Основная функция оценки навыка ───────────────────────────────────────────

def evaluate_skill(skill: dict, indicators: dict, grade: str) -> dict | None:
    """
    Вычисляет skill_score и формирует детализированный результат для одного навыка.

    Возвращает None, если ожидаемый уровень для grade не определён в эталоне
    или если соответствующий ключ уровня отсутствует в skill["levels"].
    """
    # Определяем ожидаемый уровень для грейда сотрудника (число)
    expected_num = skill.get("expected_min_level", {}).get(grade)
    if expected_num is None:
        return None

    levels = skill.get("levels", {})

    # Находим ключ уровня в эталоне, соответствующий expected_num
    expected_key = get_expected_key(levels, expected_num)
    if expected_key is None:
        # expected_min_level указывает на уровень, которого нет в levels — пропускаем
        return None

    expected_lvl_data = levels[expected_key]
    expected_inds = expected_lvl_data.get("indicators", [])
    total_expected = len(expected_inds)

    # ── Детализация индикаторов с разделением на «есть данные» / «нет данных» ─
    # Вес индикатора: явное поле weight → иначе 2.0 для critical, 1.0 для остальных.
    indicators_detail = []
    weight_with_data  = 0.0   # сумма весов измеренных индикаторов
    wmet_with_data    = 0.0   # взвешенная сумма выполненных среди измеренных
    weight_expected   = 0.0   # сумма весов всех ожидаемых индикаторов
    inds_no_data      = []

    for ind in expected_inds:
        weight     = float(ind.get("weight", 2.0 if ind.get("critical") else 1.0))
        actual_val = indicators.get(ind["indicator_id"])
        has_data   = actual_val is not None
        met        = check_indicator(ind, indicators) if has_data else False

        weight_expected += weight
        detail = {
            "indicator_id": ind["indicator_id"],
            "description":  ind.get("description", ""),
            "data_source":  ind.get("data_source", ""),
            "operator":     ind["operator"],
            "threshold":    ind["threshold"],
            "weight":       weight,
            "actual_value": actual_val,
            "has_data":     has_data,
            "met":          met,
        }
        indicators_detail.append(detail)

        if has_data:
            weight_with_data += weight
            if met:
                wmet_with_data += weight
        else:
            inds_no_data.append(detail)

    # Для coverage используем количество (не вес) — чтобы смысл не менялся
    total_with_data = sum(1 for d in indicators_detail if d["has_data"])
    coverage = total_with_data / total_expected if total_expected > 0 else 0.0

    # ── Взвешенный бонус за следующий уровень ────────────────────────────────
    next_key       = get_next_key(levels, expected_key)
    wmet_next      = 0.0
    if next_key:
        for ind in levels[next_key].get("indicators", []):
            w = float(ind.get("weight", 2.0 if ind.get("critical") else 1.0))
            if check_indicator(ind, indicators):
                wmet_next += w

    # ── Взвешенная формула с раздельной нормализацией ────────────────────────
    # Основная часть: взвешенная доля выполненных среди измеренных.
    # Бонус: нормируется на weight_expected (полный знаменатель ожидаемого уровня).
    if weight_with_data > 0:
        base_score  = wmet_with_data / weight_with_data
        bonus_score = (0.5 * wmet_next / weight_expected) if weight_expected > 0 else 0.0
        skill_score = min(base_score + bonus_score, 1.0)
    else:
        skill_score = 0.0

    # ── Статус ───────────────────────────────────────────────────────────────
    # "low_data"  — покрытие ниже порога: оценка ненадёжна из-за нехватки данных,
    #               а не из-за низкого уровня компетенции разработчика.
    # "meets"     — покрытие достаточно и балл выше порога.
    # "below"     — покрытие достаточно, но балл ниже порога.
    if coverage < MIN_COVERAGE:
        status = "low_data"
    elif skill_score >= MEETS_THRESHOLD:
        status = "meets"
    else:
        status = "below"

    met_expected_count = sum(1 for d in indicators_detail if d.get("met"))
    met_next_count = 0
    if next_key:
        for ind in levels[next_key].get("indicators", []):
            if check_indicator(ind, indicators):
                met_next_count += 1

    return {
        "skill_name":          skill["skill_name"],
        "display_name":        skill["display_name"],
        "type":                skill["type"],
        "expected_level":      expected_num,
        "expected_level_key":  expected_key,
        "expected_level_desc": expected_lvl_data.get("description", ""),
        "skill_score":         round(skill_score, 4),
        "wmet_expected":       round(wmet_with_data, 3),
        "weight_expected":     round(weight_expected, 3),
        "met_expected":        met_expected_count,
        "met_count":           total_with_data,
        "total_expected":      total_expected,
        "coverage":            round(coverage, 4),
        "wmet_next":           round(wmet_next, 3),
        "met_next":            met_next_count,
        "status":              status,
        "indicators_detail":   indicators_detail,
    }


# ─── Точка входа ──────────────────────────────────────────────────────────────

def main():
    """Загружает профиль, оценивает навыки и сохраняет evaluation_result.json."""
    print("[evaluate] Загрузка данных...")

    if not ETALON_PATH.exists():
        print(f"[evaluate] ОШИБКА: эталон не найден: {ETALON_PATH}")
        return
    if not PROFILE_PATH.exists():
        print(f"[evaluate] ОШИБКА: профиль не найден ({PROFILE_PATH}). "
              "Сначала запустите collect_data.py.")
        return

    etalon  = load_json(str(ETALON_PATH))
    profile = load_json(str(PROFILE_PATH))

    meta       = profile["_meta"]
    indicators = profile.get("indicators", {})
    grade      = meta["expected_grade"]

    print(f"[evaluate] {meta['employee_name']} ({meta['employee_id']}), грейд: {grade}")
    print("[evaluate] Вычисление skill_score...")
    print()

    skills_result: dict[str, dict] = {}
    for skill in etalon["skills"]:
        sid = skill["id"]
        result = evaluate_skill(skill, indicators, grade)

        if result is None:
            print(f"  [SKIP] {sid}: уровень для грейда '{grade}' не описан в эталоне")
            continue

        skills_result[sid] = result
        bar = "#" * round(result["skill_score"] * 10) + "." * (10 - round(result["skill_score"] * 10))
        print(
            f"  {result['display_name']:35s} "
            f"{result['met_count']}/{result['total_expected']} met  "
            f"[{bar}] {result['skill_score']:.4f}  {result['status']}"
        )

    # ── Интегральный балл: только навыки с достаточным покрытием данных ────────
    # Навыки со статусом "low_data" исключаются — их балл ненадёжен
    # из-за отсутствия артефактов в источнике, а не из-за уровня разработчика.
    scorable = [s for s in skills_result.values() if s["status"] != "low_data"]
    if scorable:
        avg = sum(s["skill_score"] for s in scorable) / len(scorable)
        overall_score = round(avg * 100, 2)
    else:
        overall_score = 0.0

    evaluation = {
        "employee_id":    meta["employee_id"],
        "employee_name":  meta["employee_name"],
        "period":         meta["period"],
        "expected_grade": grade,
        "overall_score":  overall_score,
        "evaluated_at":   now_iso(),
        "formula":         "skill_score = min(wmet_with_data/weight_with_data + 0.5*wmet_next/weight_expected, 1.0)",
        "meets_threshold": MEETS_THRESHOLD,
        "skills":          skills_result,
    }

    save_json(str(RESULT_PATH), evaluation)

    meets_count    = sum(1 for s in skills_result.values() if s["status"] == "meets")
    low_data_count = sum(1 for s in skills_result.values() if s["status"] == "low_data")
    print()
    print(f"[evaluate] Навыков 'meets':    {meets_count}/{len(skills_result)}")
    print(f"[evaluate] Навыков 'low_data': {low_data_count}/{len(skills_result)} "
          f"(исключены из интегрального балла)")
    print(f"[evaluate] Интегральный балл:  {overall_score:.1f} / 100 "
          f"(по {len(scorable)} навыкам с достаточными данными)")
    print(f"[evaluate] Результат сохранён: {RESULT_PATH}\n")


if __name__ == "__main__":
    main()
