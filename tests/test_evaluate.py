"""
tests/test_evaluate.py — unit-тесты математического ядра (evaluate_skill).

Тестируют:
  - корректность взвешенной формулы skill_score
  - статусы meets / below / low_data
  - вклад критических индикаторов (weight=2.0)
  - бонус за следующий уровень, ограниченный min(..., 1.0)
  - поведение при None-значениях (индикатор без данных)
  - возврат None при отсутствии грейда в эталоне
"""

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

from src.evaluate import evaluate_skill, MIN_COVERAGE, MEETS_THRESHOLD


# ── Вспомогательная фикстура эталонного навыка ────────────────────────────────

@pytest.fixture()
def skill():
    """
    Навык с тремя индикаторами уровня 1 (Junior) и одним на уровне 2 (Middle).

    Индикатор ci_active помечен critical=True → default weight=2.0.
    Это позволяет проверить, что вес действительно влияет на формулу.
    """
    return {
        "skill_name": "git_quality",
        "display_name": "Качество Git-практик",
        "type": "hard",
        "expected_min_level": {"Junior": 1, "Middle": 2},
        "levels": {
            "1": {
                "description": "Junior-уровень",
                "indicators": [
                    {"indicator_id": "commit_count",     "operator": ">=", "threshold": 5},
                    {"indicator_id": "commit_msg_ratio", "operator": ">=", "threshold": 0.5},
                    {"indicator_id": "ci_active",        "operator": "==", "threshold": True, "critical": True},
                ],
            },
            "2": {
                "description": "Middle-уровень",
                "indicators": [
                    {"indicator_id": "pr_review_count", "operator": ">=", "threshold": 3},
                ],
            },
        },
    }


# ── Тест 1: статус «meets» при полном покрытии ────────────────────────────────

def test_meets_status_all_indicators_present_and_met(skill):
    """Все три индикатора присутствуют и выполнены → skill_score = 1.0, status = meets."""
    indicators = {
        "commit_count":     10,
        "commit_msg_ratio": 0.8,
        "ci_active":        True,
    }
    result = evaluate_skill(skill, indicators, "Junior")

    assert result is not None
    assert result["skill_score"] == 1.0
    assert result["status"] == "meets"
    assert result["coverage"] == pytest.approx(1.0)


# ── Тест 2: статус «below» при достаточном покрытии, но низком балле ─────────

def test_below_status_when_critical_indicator_not_met(skill):
    """
    Критический индикатор ci_active (weight=2.0) не выполнен.
    Взвешенный балл: wmet=1.0 / weight_with_data=4.0 = 0.25 < 0.70 → below.

    Без весов (простое среднее) было бы 1/3 = 0.33 — результат тот же,
    но вес критического индикатора делает падение более выраженным.
    """
    indicators = {
        "commit_count":     10,    # met  (weight=1.0)
        "commit_msg_ratio": 0.3,   # NOT met: 0.3 < 0.5  (weight=1.0)
        "ci_active":        False, # NOT met  (critical, weight=2.0)
    }
    result = evaluate_skill(skill, indicators, "Junior")

    assert result is not None
    assert result["status"] == "below"
    assert result["skill_score"] == pytest.approx(1.0 / 4.0)  # wmet=1 / w=4


# ── Тест 3: статус «low_data» при недостаточном покрытии ─────────────────────

def test_low_data_status_when_coverage_below_threshold(skill):
    """
    Только 1 из 3 индикаторов имеет данные → coverage = 1/3 ≈ 0.33 < MIN_COVERAGE (0.35).
    Результат: low_data, навык не участвует в интегральном балле.
    """
    indicators = {
        "commit_count": 20,   # только этот индикатор присутствует
        # commit_msg_ratio и ci_active отсутствуют в словаре (нет данных)
    }
    result = evaluate_skill(skill, indicators, "Junior")

    assert result is not None
    assert result["status"] == "low_data"
    assert result["coverage"] == pytest.approx(1 / 3, rel=1e-3)


# ── Тест 4: None при отсутствии грейда в expected_min_level ──────────────────

def test_returns_none_for_unknown_grade(skill):
    """Грейд Lead не определён в expected_min_level → evaluate_skill возвращает None."""
    result = evaluate_skill(skill, {"commit_count": 10}, "Lead")
    assert result is None


# ── Тест 5: балл ограничен 1.0 даже при выполнении бонусных индикаторов ──────

def test_score_capped_at_one_with_next_level_bonus(skill):
    """
    Все ожидаемые индикаторы выполнены (base_score=1.0) + выполнен бонусный индикатор.
    Формула: min(1.0 + 0.5 * wmet_next / weight_expected, 1.0) = 1.0.
    """
    indicators = {
        "commit_count":     10,
        "commit_msg_ratio": 0.9,
        "ci_active":        True,
        "pr_review_count":  5,    # бонусный индикатор уровня 2 (Middle)
    }
    result = evaluate_skill(skill, indicators, "Junior")

    assert result is not None
    assert result["skill_score"] == pytest.approx(1.0)
    assert result["status"] == "meets"


# ── Тест 6: вес критического индикатора влияет на формулу ────────────────────

def test_critical_indicator_weight_affects_score(skill):
    """
    Выполнен только ci_active (critical, weight=2.0); commit_count и commit_msg_ratio — нет.
    Взвешенный balл: wmet=2.0 / weight_with_data=4.0 = 0.5.
    Без весов было бы 1/3 ≈ 0.33 — разница подтверждает работу весового коэффициента.
    """
    indicators = {
        "commit_count":     2,     # NOT met: 2 < 5  (weight=1.0)
        "commit_msg_ratio": 0.2,   # NOT met: 0.2 < 0.5 (weight=1.0)
        "ci_active":        True,  # met  (critical, weight=2.0)
    }
    result = evaluate_skill(skill, indicators, "Junior")

    assert result is not None
    # weighted: wmet=2 / w_with_data=4 = 0.5
    assert result["skill_score"] == pytest.approx(0.5)
    # unweighted было бы 1/3 ≈ 0.333 — тест подтверждает, что применяются веса
    assert result["skill_score"] > (1 / 3)


# ── Тест 7: None-индикаторы не входят в знаменатель ─────────────────────────

def test_none_indicators_excluded_from_denominator(skill):
    """
    commit_msg_ratio отсутствует в данных (None).
    Знаменатель: только commit_count + ci_active → weight_with_data = 3.0.
    score = (1.0 + 2.0) / 3.0 = 1.0 (оба выполнены).
    Если бы None считался как «не выполнен», score был бы 3/4 = 0.75.
    """
    indicators = {
        "commit_count": 10,   # met (weight=1.0)
        "ci_active":    True, # met (weight=2.0)
        # commit_msg_ratio — нет данных
    }
    result = evaluate_skill(skill, indicators, "Junior")

    assert result is not None
    assert result["skill_score"] == pytest.approx(1.0)  # 3.0 / 3.0
    assert result["status"] == "meets"
    assert result["coverage"] == pytest.approx(2 / 3, rel=1e-3)
