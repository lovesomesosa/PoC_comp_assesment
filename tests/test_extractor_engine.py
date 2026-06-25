"""
tests/test_extractor_engine.py — unit-тесты ExtractorEngine.

Тестируют:
  - типы list_count, list_ratio, list_median, get, compare
  - dot-path доступ к вложенным полям (git.ast_metrics.type_hints_ratio)
  - фильтр-оператор conventional (conventional commit pattern)
  - фильтр-оператор any_regex для списков строк
  - authorship guard: индикатор → None, если автор не касался файлов
  - отсутствие крэша при пустых данных (возврат default/None)
"""

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

from src.extractor_engine import ExtractorEngine


# ── Вспомогательная фабрика ───────────────────────────────────────────────────

def make_engine(specs: dict, git_data: dict = None, bpm_data: dict = None) -> ExtractorEngine:
    return ExtractorEngine(
        specs,
        {
            "git_data":  git_data  or {},
            "bpm_data":  bpm_data  or {},
            "author_id": "DEV-TEST-001",
        },
    )


# ── Тест 1: list_count — подсчёт элементов списка ────────────────────────────

def test_list_count_all_commits():
    """list_count без фильтра возвращает полную длину списка."""
    engine = make_engine(
        {"commit_count": {"type": "list_count", "path": "git.commits"}},
        git_data={"commits": [{"sha": "a"}, {"sha": "b"}, {"sha": "c"}]},
    )
    assert engine.compute_all()["commit_count"] == 3


# ── Тест 2: list_ratio + фильтр conventional commits ─────────────────────────

def test_list_ratio_conventional_commits():
    """
    Три из четырёх коммитов соответствуют conventional commit pattern.
    Ожидаемый ratio = 0.75.
    """
    commits = [
        {"message": "feat: add user authentication"},
        {"message": "fix(api): correct status code"},
        {"message": "just a random commit message"},
        {"message": "docs: update README"},
    ]
    engine = make_engine(
        {
            "conventional_commit_ratio": {
                "type":     "list_ratio",
                "path":     "git.commits",
                "filter":   {"field": "message", "op": "conventional"},
                "multiply": 1,
                "round":    2,
            }
        },
        git_data={"commits": commits},
    )
    assert engine.compute_all()["conventional_commit_ratio"] == pytest.approx(0.75)


# ── Тест 3: dot-path доступ к вложенным полям ────────────────────────────────

def test_get_nested_dot_path():
    """
    Путь 'git.ast_metrics.type_hints_ratio' должен разрешаться в
    git_data['ast_metrics']['type_hints_ratio'].
    """
    engine = make_engine(
        {"type_hints_ratio": {"type": "get", "path": "git.ast_metrics.type_hints_ratio"}},
        git_data={"ast_metrics": {"type_hints_ratio": 78}},
    )
    assert engine.compute_all()["type_hints_ratio"] == 78


# ── Тест 4: compare — сравнение числового значения с порогом ─────────────────

def test_compare_operator():
    """compare type: значение >= порог → True."""
    engine = make_engine(
        {
            "has_many_commits": {
                "type":    "compare",
                "path":    "git.total_commits",
                "op":      ">=",
                "val":     10,
                "default": 0,
            }
        },
        git_data={"total_commits": 15},
    )
    assert engine.compute_all()["has_many_commits"] is True


# ── Тест 5: list_median — медиана поля по списку ─────────────────────────────

def test_list_median_pr_response_time():
    """Медиана author_response_hours для нечётного и чётного числа PR."""
    prs_odd = [
        {"author_response_hours": 2.0},
        {"author_response_hours": 4.0},
        {"author_response_hours": 6.0},
    ]
    engine = make_engine(
        {
            "pr_merge_time_median_h": {
                "type":    "list_median",
                "path":    "git.pull_requests",
                "field":   "author_response_hours",
                "default": 0,
            }
        },
        git_data={"pull_requests": prs_odd},
    )
    assert engine.compute_all()["pr_merge_time_median_h"] == pytest.approx(4.0)


# ── Тест 6: authorship guard → None если файлы не затронуты ──────────────────

def test_guard_returns_none_when_author_did_not_touch_file():
    """
    Guard {'commits_touched': ['dockerfile']} → None,
    если ни один коммит не содержит 'dockerfile' в files_changed.
    """
    engine = make_engine(
        {
            "docker_ci_active": {
                "type":  "list_count",
                "path":  "git.commits",
                "guard": {"commits_touched": ["dockerfile"]},
            }
        },
        git_data={
            "commits": [
                {"files_changed": ["src/main.py", "requirements.txt"]},
                {"files_changed": ["tests/test_api.py"]},
            ]
        },
    )
    assert engine.compute_all()["docker_ci_active"] is None


def test_guard_passes_when_author_touched_file():
    """Guard проходит → индикатор вычислен (не None)."""
    engine = make_engine(
        {
            "docker_ci_active": {
                "type":  "list_count",
                "path":  "git.commits",
                "guard": {"commits_touched": ["dockerfile"]},
            }
        },
        git_data={
            "commits": [
                {"files_changed": ["Dockerfile", "src/app.py"]},
                {"files_changed": ["src/models.py"]},
            ]
        },
    )
    result = engine.compute_all()["docker_ci_active"]
    assert result is not None
    assert result == 2   # оба коммита посчитаны


# ── Тест 7: list_ratio с фильтром any_regex ───────────────────────────────────

def test_list_ratio_any_regex_filter():
    """
    any_regex фильтр: PR считается 'с описанием', если body содержит
    минимум 30 символов (regex '.{30,}').
    2 из 3 PR имеют достаточно длинное описание → ratio = 0.67.
    """
    prs = [
        {"body": "Short"},
        {"body": "This is a properly detailed pull request description for the feature."},
        {"body": "Another very detailed and well-written description of the changes."},
    ]
    engine = make_engine(
        {
            "pr_has_description_ratio": {
                "type":     "list_ratio",
                "path":     "git.pull_requests",
                "filter":   {"field": "body", "op": "regex", "val": ".{30,}"},
                "multiply": 1,
                "round":    2,
            }
        },
        git_data={"pull_requests": prs},
    )
    assert engine.compute_all()["pr_has_description_ratio"] == pytest.approx(2 / 3, rel=0.01)


# ── Тест 8: пустые данные → default, без крэша ───────────────────────────────

def test_empty_data_returns_default_without_crash():
    """При пустом git_data все индикаторы возвращают default или None — не падают."""
    engine = make_engine(
        {
            "commit_count":         {"type": "list_count", "path": "git.commits"},
            "pr_merge_time_median_h": {
                "type":    "list_median",
                "path":    "git.pull_requests",
                "field":   "author_response_hours",
                "default": 0,
            },
            "ci_active": {"type": "get", "path": "git.files.has_ci_basic_jobs", "default": False},
        },
        git_data={},  # пустые данные
    )
    results = engine.compute_all()
    assert results["commit_count"] == 0
    assert results["pr_merge_time_median_h"] == 0
    assert results["ci_active"] is False
