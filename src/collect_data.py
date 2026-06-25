"""
collect_data.py — вычисляет значения индикаторов по синтетическим данным
и сохраняет фактический профиль сотрудника (employee_profile.json).

Логика по типу источника данных (data_source в эталоне):
    git_files     — проверка содержимого файлов репозитория
    git_commits   — статистика по коммитам
    git_branches  — анализ имён веток
    git_ast       — метрики кода (async, type hints)
    pr_data       — метрики Pull Request
    pr_comments   — review-комментарии
    hr_interview  — ответы на HR-вопросы
    llm_analysis  — вызов LLM через OpenRouter (или заглушка)
"""

import json
import os
import re
import statistics
import sys
from pathlib import Path
from dotenv import load_dotenv 

# Загружаем переменные окружения из .env
load_dotenv()

# Добавляем корень проекта в sys.path, чтобы импортировать utils
ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

from src.utils import load_json, save_json, now_iso  # noqa: E402
from src.llm_client import call_llm  # <-- ИМПОРТИРУЕМ call_llm ИЗ ОТДЕЛЬНОГО МОДУЛЯ

# ─── Пути ─────────────────────────────────────────────────────────────────────
ETALON_PATH   = ROOT / "config" / "etalon_prototype.json"
GIT_PATH      = ROOT / "data" / "synthetic" / "git_data.json"
BPM_PATH      = ROOT / "data" / "synthetic" / "bpm_data.json"
HR_PATH       = ROOT / "data" / "synthetic" / "hr_data.json"
ARTIFACTS_PATH = ROOT / "data" / "synthetic" / "artifacts.json"
PROFILE_PATH  = ROOT / "data" / "actual_profiles" / "employee_profile.json"

AUTHOR_ID = "DEV-001"

# ─── ВСЕ ОПРЕДЕЛЕНИЯ _STUB_RESULTS, _llm_stub, call_llm УДАЛЕНЫ ──────────────
# Они теперь живут в src/llm_client.py

# ─── Форматирование артефактов (без изменений) ───────────────────────────────

def _fmt_pr_descriptions(prs: list) -> str:
    parts = []
    for pr in prs:
        parts.append(f"=== {pr['pr_id']}: {pr.get('title', '')} ===\n{pr.get('body', '')}")
    return "\n\n".join(parts)


def _fmt_review_comments(comments: list) -> str:
    parts = []
    for c in comments:
        parts.append(f"[{c['pr_id']} / {c.get('comment_id', '')}] {c.get('body', '')}")
    return "\n\n".join(parts)


def _fmt_commit_messages(commits: list) -> str:
    lines = [f"{c['short_hash']}: {c['message']}" for c in commits]
    return "\n".join(lines)


def _fmt_commits_with_files(commits: list) -> str:
    parts = []
    for c in commits:
        files = ", ".join(c.get("files_changed", []))
        parts.append(f"[{c['short_hash']}] {c['message']}\n  Файлы: {files}")
    return "\n\n".join(parts)


def _fmt_bpm_comments(comments: list) -> str:
    parts = []
    for c in comments:
        parts.append(f"[{c['task_id']}] {c['body']}")
    return "\n\n".join(parts)


# Индикаторы, которым нужен контент из документации (README + ADR)
_DOCS_LLM_INDICATORS = {
    "sql_justifies_db_choice", "docker_readme_docker_run", "rest_api_guidelines",
    "broker_choice_adr", "redis_caching_strategy_doc", "git_branching_doc",
    "linux_readme_no_linux", "linux_basic_commands_mentioned",
    "k8s_no_kubectl_mention", "k8s_kubectl_mentioned",
    "test_strategy_doc", "micro_adr_boundaries", "micro_decomposition_plan",
    "cr_technical_docs", "cr_review_guidelines",
    "mon_sli_slo_doc", "mon_post_mortem_template",
}

# Индикаторы, которым нужны review-комментарии + BPM-комментарии
_REVIEW_LLM_INDICATORS = {
    "sql_conducts_tech_talk", "docker_best_practices_discussion",
    "broker_tech_talk", "git_training", "k8s_debug_communication", "k8s_training",
    "oop_mentoring", "cr_initiates_discussions", "cr_tech_talks",
    "cr_business_communication", "mon_training",
    # Конвертированные из pr_comments -> llm_analysis
    "docker_reviews", "rest_breaking_change_warning", "rest_design_reviews",
    "redis_reviews", "git_review_comments", "cicd_no_pr_mention", "cicd_reads_logs",
    "linux_infra_review", "oop_arch_reviews", "test_reviews",
    "micro_ignore_network_errors", "micro_eventual_consistency_discussion",
    "cr_no_comments", "cr_prs_approved_without_dialogue", "cr_few_meaningful_comments",
    "cr_comments_arch_sec_perf", "mon_metric_analysis",
    "pr_author_response_hours_l3", "pr_self_review_comments_ratio",
    "cra_ignored_comments_ratio", "cra_ignored_comments_ratio_l2",
    "cra_ignored_comments_ratio_l3", "cra_disagreement_comments_count",
    "crr_deep_comments_median", "crr_long_comments_ratio",
}


def _full_soft_artifacts(prs, reviews, bpm_cmnts):
    return (
        "=== PR-описания ===\n" + _fmt_pr_descriptions(prs) +
        "\n\n=== Review-комментарии ===\n" + _fmt_review_comments(reviews) +
        "\n\n=== Комментарии в задачах ===\n" + _fmt_bpm_comments(bpm_cmnts)
    )


def get_artifacts_for_indicator(indicator_id: str, artifacts: dict, git_data: dict) -> str:
    prs = artifacts.get("pr_descriptions", [])
    reviews = artifacts.get("review_comments_by_author", [])
    bpm_cmnts = artifacts.get("bpm_comments", [])
    commits = git_data.get("commits", [])
    readme = artifacts.get("readme_content", "")
    adr = artifacts.get("adr_content", "")

    # ── Прототипные LLM индикаторы ───────────────────────────────────────────
    if indicator_id in ("py_code_quality_l2", "pr_description_quality_l2", "pr_description_structured"):
        return _fmt_pr_descriptions(prs)
    elif indicator_id in ("py_arch_pr_comments_quality", "git_review_comment_depth"):
        return _fmt_review_comments(reviews)
    elif indicator_id == "docker_best_practices_review":
        return artifacts.get("dockerfile_content", "Dockerfile не найден")
    elif indicator_id in ("git_commit_message_quality", "commit_message_changelog_ready"):
        return _fmt_commit_messages(commits[:20])
    elif indicator_id == "commit_atomicity_llm":
        return _fmt_commits_with_files(commits[:10])

    # ── Soft LLM индикаторы (новые CP-/CM-/DM-/LPD-/CI-/LM- и старые *-llm) ──
    elif indicator_id.startswith(("CP-", "CM-", "DM-", "LPD-", "CI-", "LM-")) \
            or indicator_id.endswith("-llm"):
        return _full_soft_artifacts(prs, reviews, bpm_cmnts)

    # ── Hard/process LLM индикаторы: документация ────────────────────────────
    elif indicator_id in _DOCS_LLM_INDICATORS:
        return (
            "=== README.md ===\n" + readme +
            "\n\n=== ADR / Архитектурные документы ===\n" + adr
        )

    # ── Hard/process LLM индикаторы: review + BPM ────────────────────────────
    elif indicator_id in _REVIEW_LLM_INDICATORS:
        return (
            "=== Review-комментарии автора ===\n" + _fmt_review_comments(reviews) +
            "\n\n=== Комментарии в задачах BPM ===\n" + _fmt_bpm_comments(bpm_cmnts) +
            "\n\n=== PR-описания ===\n" + _fmt_pr_descriptions(prs)
        )

    else:
        return _fmt_pr_descriptions(prs)


# ─── Вычисление индикаторов (без изменений) ──────────────────────────────────

def _check_git_files(ind_id: str, git_data: dict):
    files = git_data.get("files", {})
    if ind_id == "py_has_framework_deps":
        return files.get("has_framework_dep", False)
    elif ind_id == "docker_has_compose_multiservice":
        return files.get("compose_services_count", 0)
    elif ind_id == "docker_multistage":
        dockerfile = files.get("dockerfile_content", "")
        return bool(re.search(r"FROM\s+\S+\s+AS\s+\w+", dockerfile, re.IGNORECASE))
    elif ind_id == "docker_ci_build":
        return files.get("ci_has_docker_build", False)
    return None


def _check_git_commits(ind_id: str, git_data: dict):
    commits = git_data.get("commits", [])
    if not commits:
        return None
    if ind_id == "py_has_rest_commits":
        pattern = re.compile(r"router|view|endpoint", re.IGNORECASE)
        return any(any(pattern.search(f) for f in c.get("files_changed", [])) for c in commits)
    elif ind_id == "docker_has_dockerfile_commits":
        return any("Dockerfile" in c.get("files_changed", []) for c in commits)
    elif ind_id == "commit_short_message_ratio":
        short = sum(1 for c in commits if len(c["message"]) < 10)
        return round(short / len(commits) * 100, 2)
    elif ind_id == "commit_median_files_changed":
        return statistics.median(c["files_count"] for c in commits)
    elif ind_id == "commit_conventional_ratio":
        pat = re.compile(r"^(feat|fix|chore|refactor|docs|test|ci|perf|build)(\(.+\))?:")
        conventional = sum(1 for c in commits if pat.match(c["message"]))
        return round(conventional / len(commits) * 100, 2)
    elif ind_id == "commit_stoplist_ratio":
        stoplist = {"fix", "wip", "test", "update", "...", ".", "changes", "minor"}
        bad = sum(1 for c in commits if c["message"].strip().lower() in stoplist)
        return round(bad / len(commits) * 100, 2)
    return None


def _check_git_ast(ind_id: str, git_data: dict):
    ast = git_data.get("ast_metrics", {})
    if ind_id == "py_has_async":
        return ast.get("async_functions_count", 0) > 0
    elif ind_id == "py_type_hints_ratio":
        return ast.get("type_hints_ratio", 0.0)
    return None


def _check_git_branches(ind_id: str, git_data: dict):
    branches = [b for b in git_data.get("branches", []) if b.get("author_id") == AUTHOR_ID]
    if not branches:
        return 0.0
    if ind_id == "git_feature_branches_ratio":
        pat = re.compile(r"^(feature|fix|hotfix|chore)/")
        with_prefix = sum(1 for b in branches if pat.match(b["name"]))
        return round(with_prefix / len(branches) * 100, 2)
    elif ind_id == "git_branches_with_bpm_id":
        pat = re.compile(r"[A-Z]+-\d+")
        with_id = sum(1 for b in branches if pat.search(b["name"]))
        return round(with_id / len(branches) * 100, 2)
    return None


def _check_pr_data(ind_id: str, git_data: dict):
    prs = [p for p in git_data.get("pull_requests", []) if p.get("author_id") == AUTHOR_ID]
    if ind_id == "git_pr_author_count":
        return len(prs)
    elif ind_id == "pr_description_min_ratio":
        with_desc = sum(1 for p in prs if len(p.get("body", "")) >= 50)
        return round(with_desc / len(prs) * 100, 2) if prs else 0
    elif ind_id in ("pr_median_lines_changed", "pr_median_lines_changed_l3"):
        lines = [p["lines_added"] + p["lines_deleted"] for p in prs]
        return statistics.median(lines) if lines else 0
    elif ind_id == "pr_author_response_hours":
        hours = [p.get("author_response_hours", 0) for p in prs]
        return statistics.median(hours) if hours else 0
    return None


def _check_pr_comments(ind_id: str, git_data: dict):
    if ind_id == "git_pr_review_comments":
        comments = [
            c for c in git_data.get("review_comments", [])
            if c.get("author_id") == AUTHOR_ID
            and c.get("target_author_id") != AUTHOR_ID
            and len(c.get("body", "")) > 20
        ]
        return len(comments)
    return None


def _check_hr_interview(ind_id: str, hr_data: dict):
    return hr_data.get("answers", {}).get(ind_id)


def compute_all_indicators(etalon: dict, git_data: dict,
                           hr_data: dict, artifacts: dict) -> tuple[dict, dict]:
    indicators = {}
    llm_details = {}

    for skill in etalon["skills"]:
        for level_key, level_data in skill["levels"].items():
            for ind in level_data["indicators"]:
                ind_id = ind["indicator_id"]
                src = ind["data_source"]
                if ind_id in indicators:
                    continue

                value = None
                if src == "git_files":
                    value = _check_git_files(ind_id, git_data)
                elif src == "git_commits":
                    value = _check_git_commits(ind_id, git_data)
                elif src == "git_ast":
                    value = _check_git_ast(ind_id, git_data)
                elif src == "git_branches":
                    value = _check_git_branches(ind_id, git_data)
                elif src == "pr_data":
                    value = _check_pr_data(ind_id, git_data)
                elif src == "pr_comments":
                    value = _check_pr_comments(ind_id, git_data)
                elif src == "hr_interview":
                    value = _check_hr_interview(ind_id, hr_data)
                elif src == "llm_analysis":
                    artifacts_text = get_artifacts_for_indicator(ind_id, artifacts, git_data)
                    prompt = ind.get("llm_prompt", "").replace("{artifacts}", artifacts_text)
                    llm_result = call_llm(ind_id, prompt)  # <-- ВЫЗЫВАЕМ ИЗ ИМПОРТИРОВАННОГО МОДУЛЯ
                    llm_details[ind_id] = llm_result
                    value = llm_result.get("score", False)

                if value is None:
                    print(f"  [WARN] Не вычислен индикатор: {ind_id} (src={src})")
                indicators[ind_id] = value

    return indicators, llm_details


def main():
    print("[collect_data] Загрузка данных...")
    etalon    = load_json(str(ETALON_PATH))
    git_data  = load_json(str(GIT_PATH))
    load_json(str(BPM_PATH))  # для проверки целостности
    hr_data   = load_json(str(HR_PATH))
    artifacts = load_json(str(ARTIFACTS_PATH))

    print("[collect_data] Вычисление индикаторов...")
    indicators, llm_details = compute_all_indicators(etalon, git_data, hr_data, artifacts)

    profile = {
        "_meta": {
            "employee_id": AUTHOR_ID,
            "employee_name": "Иванов Иван",
            "period": {"start": git_data["period_start"], "end": git_data["period_end"]},
            "expected_grade": "Middle",
            "etalon_used": "config/etalon_prototype.json",
            "generated_at": now_iso(),
        },
        "indicators": indicators,
        "llm_details": llm_details,
    }

    save_json(str(PROFILE_PATH), profile)
    print(f"[collect_data] Профиль сохранён: {PROFILE_PATH}")
    print(f"[collect_data] Вычислено индикаторов: {len(indicators)}\n")


if __name__ == "__main__":
    main()
