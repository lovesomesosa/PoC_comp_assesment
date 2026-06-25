from __future__ import annotations

import copy
import json
import logging
from pathlib import Path


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parent
CONFIG_DIR = BASE_DIR / "config"
OUTPUT_PATH = CONFIG_DIR / "etalon_full.json"

# ─── Константы ────────────────────────────────────────────────────────────────

TYPE_BY_PREFIX: dict[str, str] = {
    "hard_": "hard",
    "proc_": "process",
    "soft_": "soft",
}

DEFAULT_MIN_LEVEL: dict[str, dict[str, int]] = {
    "hard":    {"Junior": 2, "Middle": 3, "Senior": 4, "Lead": 4},
    "process": {"Junior": 2, "Middle": 3, "Senior": 4, "Lead": 4},
    "soft":    {"Junior": 1, "Middle": 2, "Senior": 3, "Lead": 3},
}

# data_source, которые нельзя автоматически посчитать → переводим в llm_analysis
LLM_SOURCES: set[str] = {"internal_knowledge", "chat_logs", "docs_pr", "docs"}

# Суффикс LLM-индикатора по числовому ключу уровня (после конвертации Junior→1)
LEVEL_TO_SUFFIX: dict[str, str] = {"1": "J", "2": "M", "3": "S"}
LEVEL_TO_GRADE:  dict[str, str] = {"1": "Junior", "2": "Middle", "3": "Senior"}

# Домен навыка для LLM-промптов hard-индикаторов
SKILL_DOMAIN: dict[str, str] = {
    "hard_python":            "разработке на Python",
    "hard_sql_databases":     "базам данных и SQL",
    "hard_docker":            "контейнеризации и Docker",
    "hard_rest_api_design":   "проектированию REST API",
    "hard_message_brokers":   "брокерам сообщений и event-driven архитектуре",
    "hard_redis_caching":     "кэшированию и Redis",
    "hard_git":               "Git и инженерным практикам",
    "hard_ci_cd":             "CI/CD и автоматизации деплоя",
    "hard_linux_admin":       "Linux и системному администрированию",
    "hard_kubernetes":        "Kubernetes и оркестрации контейнеров",
    "hard_oop_patterns":      "ООП и паттернам проектирования",
    "hard_testing":           "тестированию программного обеспечения",
    "hard_microservices":     "микросервисной архитектуре",
    "hard_code_review_comms": "инженерной культуре и code review",
    "hard_monitoring":        "мониторингу и наблюдаемости систем",
}

# Тип артефакта по оригинальному data_source (до конвертации в llm_analysis)
# "docs"   → README + ADR
# "review" → review-комментарии + BPM + PR-описания
ARTIFACTS_HINT: dict[str, str] = {
    "docs":               "docs",
    "docs_pr":            "docs",
    "internal_knowledge": "review",
    "chat_logs":          "review",
}


# ─── Вспомогательные функции ──────────────────────────────────────────────────

def load_json(path: Path) -> dict:
    logger.info("Loading %s", path.name)
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def _infer_type(skill_id: str) -> str:
    for prefix, skill_type in TYPE_BY_PREFIX.items():
        if skill_id.startswith(prefix):
            return skill_type
    return "hard"


def _get_soft_prefix(level_data: dict) -> str:
    """Извлекает двух-трёхбуквенный префикс (CP, CM, DM, LPD, CI, LM) из indicator id."""
    for ind in level_data.get("indicators", []):
        ind_id = ind.get("id") or ind.get("indicator_id", "")
        parts = ind_id.split("-")
        if len(parts) >= 2:
            return parts[0]
    return "SK"


# ─── Генерация LLM-промптов ───────────────────────────────────────────────────

_LLM_RESPONSE_SCHEMA = '''{
  "indicator_id": "{indicator_id}",
  "score": true/false,
  "confidence": 0.0–1.0,
  "reasoning": "краткое объяснение с примерами из артефактов",
  "evidence_refs": ["PR#N", "filename", "commit:<hash>"]
}'''

_SOFT_RESPONSE_SCHEMA = '''{
  "indicator_id": "{indicator_id}",
  "score": true/false,
  "confidence": 0.0–1.0,
  "reasoning": "примеры из артефактов, подтверждающие или опровергающие критерий",
  "evidence_refs": ["PR#N", "task#N", "comment_id"]
}'''


def _make_llm_prompt_hard(ind: dict, skill_id: str) -> str:
    domain = SKILL_DOMAIN.get(skill_id, "разработке программного обеспечения")
    ind_id = ind["indicator_id"]
    description = ind.get("description", "")
    schema = _LLM_RESPONSE_SCHEMA.replace("{indicator_id}", ind_id)
    return (
        f"Ты — эксперт по {domain}. Проанализируй следующие артефакты разработчика.\n\n"
        f"Оцени, выполнен ли индикатор: «{description}»\n\n"
        f"Артефакты:\n{{artifacts}}\n\n"
        f"Верни JSON:\n{schema}"
    )


def _make_llm_prompt_soft(
    skill: dict,
    level_key: str,
    level_data: dict,
    indicator_id: str,
) -> str:
    sfia_factor = skill.get("sfia_factor", skill["display_name"])
    grade = LEVEL_TO_GRADE.get(level_key, level_key)
    level_desc = level_data.get("level_description", "")
    schema = _SOFT_RESPONSE_SCHEMA.replace("{indicator_id}", indicator_id)
    return (
        f"Ты — HR-специалист и эксперт по компетенции «{sfia_factor}».\n"
        f"Оцени, соответствует ли разработчик уровню {grade} по данной компетенции.\n\n"
        f"Критерий уровня {grade}: {level_desc}\n\n"
        f"Проанализируй письменные артефакты разработчика: описания PR, "
        f"комментарии в задачах BPM, review-комментарии в чужих PR.\n\n"
        f"Артефакты:\n{{artifacts}}\n\n"
        f"Верни JSON:\n{schema}"
    )


# ─── Обогащение hard/process навыков ─────────────────────────────────────────

def enrich_hard_process_skill(skill: dict) -> dict:
    """
    Добавляет type, expected_min_level (с Lead) и конвертирует
    LLM_SOURCES-индикаторы в llm_analysis с промптами.
    """
    skill = copy.deepcopy(skill)
    skill_id = skill["id"]

    # 1. type
    if "type" not in skill:
        skill["type"] = _infer_type(skill_id)

    # 2. expected_min_level
    skill_type = skill["type"]
    if "expected_min_level" not in skill:
        skill["expected_min_level"] = copy.deepcopy(DEFAULT_MIN_LEVEL[skill_type])
    else:
        skill["expected_min_level"].setdefault("Lead", DEFAULT_MIN_LEVEL[skill_type]["Lead"])

    # 3. Конвертировать LLM_SOURCES индикаторы + унифицировать поле id → indicator_id
    for lvl_data in skill["levels"].values():
        for ind in lvl_data.get("indicators", []):
            # Некоторые source-файлы используют 'id' вместо 'indicator_id'
            if "id" in ind and "indicator_id" not in ind:
                ind["indicator_id"] = ind.pop("id")
            orig_src = ind.get("data_source", "")
            if orig_src in LLM_SOURCES:
                ind["artifacts_hint"] = ARTIFACTS_HINT.get(orig_src, "review")
                ind["data_source"] = "llm_analysis"
                if "llm_prompt" not in ind:
                    ind["llm_prompt"] = _make_llm_prompt_hard(ind, skill_id)

    return skill


# ─── Нормализация и обогащение soft навыков ──────────────────────────────────

def _normalize_soft_indicator(ind: dict) -> dict:
    """Приводит yes_no индикатор к канонической схеме агентного пайплайна."""
    ind = dict(ind)

    # Переименование полей
    if "id" in ind and "indicator_id" not in ind:
        ind["indicator_id"] = ind.pop("id")
    if "text" in ind and "description" not in ind:
        ind["description"] = ind.pop("text")

    # Добавить недостающие поля для hr_interview
    if ind.get("type") == "yes_no":
        ind.setdefault("operator", "==")
        ind.setdefault("threshold", "yes")
        ind.setdefault("unit", "string")
        ind.setdefault("data_source", "hr_interview")
        ind.setdefault("critical", False)

    return ind


def _make_soft_llm_indicator(
    skill: dict,
    level_key: str,
    level_data: dict,
    prefix: str,
) -> dict:
    """Создаёт llm_analysis индикатор для soft-навыка на данном уровне."""
    suffix = LEVEL_TO_SUFFIX.get(level_key, level_key)
    ind_id = f"{prefix}-{suffix}-llm"
    grade = LEVEL_TO_GRADE.get(level_key, level_key)
    sfia_factor = skill.get("sfia_factor", skill["display_name"])
    level_desc = level_data.get("level_description", "")

    return {
        "indicator_id": ind_id,
        "description": (
            f"Артефакты разработчика демонстрируют компетенцию «{sfia_factor}» "
            f"на уровне {grade}: {level_desc}"
        ),
        "operator": "==",
        "threshold": True,
        "unit": "boolean",
        "critical": False,
        "data_source": "llm_analysis",
        "artifacts_hint": "soft",
        "llm_prompt": _make_llm_prompt_soft(skill, level_key, level_data, ind_id),
    }


def normalize_soft_skill(skill: dict) -> dict:
    """
    Приводит soft-навык из исходного формата к канонической схеме:
    - Конвертирует ключи уровней Junior/Middle/Senior → 1/2/3
    - Фиксирует схему индикаторов (id→indicator_id, text→description, + поля)
    - Добавляет LLM-индикатор на каждый уровень
    - Добавляет type + expected_min_level (включая Lead)
    """
    skill = copy.deepcopy(skill)

    # type + expected_min_level
    skill.setdefault("type", "soft")
    if "expected_min_level" not in skill:
        skill["expected_min_level"] = copy.deepcopy(DEFAULT_MIN_LEVEL["soft"])
    else:
        skill["expected_min_level"].setdefault("Lead", DEFAULT_MIN_LEVEL["soft"]["Lead"])

    SOURCE_TO_KEY = {"Junior": "1", "Middle": "2", "Senior": "3"}
    original_levels = skill.get("levels", {})
    converted_levels: dict[str, dict] = {}

    for source_level_name, level_data in original_levels.items():
        if source_level_name not in SOURCE_TO_KEY:
            raise ValueError(
                f"Unexpected soft level key {source_level_name!r} in skill {skill.get('id')!r}"
            )
        target_key = SOURCE_TO_KEY[source_level_name]
        level_data = copy.deepcopy(level_data)

        # Нормализовать все yes_no индикаторы
        level_data["indicators"] = [
            _normalize_soft_indicator(ind)
            for ind in level_data.get("indicators", [])
        ]

        # Добавить LLM-индикатор
        prefix = _get_soft_prefix(level_data)
        llm_ind = _make_soft_llm_indicator(skill, target_key, level_data, prefix)
        level_data["indicators"].append(llm_ind)

        # Обновить detection.total_indicators
        detection = level_data.get("detection", {})
        detection["total_indicators"] = len(level_data["indicators"])
        level_data["detection"] = detection

        converted_levels[target_key] = level_data

    skill["levels"] = converted_levels
    return skill


# ─── Сборка итогового эталона ─────────────────────────────────────────────────

def build_output() -> dict:
    hard_path    = CONFIG_DIR / "etalon_hard_skills _v2.json"
    process_path = CONFIG_DIR / "etalon_process_skills_v2.json"
    soft_path    = CONFIG_DIR / "etalon_sfia_soft_skills_v2.json"

    hard_data    = load_json(hard_path)
    process_data = load_json(process_path)
    soft_data    = load_json(soft_path)

    hard_skills    = [enrich_hard_process_skill(s) for s in hard_data.get("skills", [])]
    process_skills = [enrich_hard_process_skill(s) for s in process_data.get("skills", [])]
    soft_skills    = [normalize_soft_skill(s) for s in soft_data.get("skills", [])]

    logger.info(
        "Loaded %d hard, %d process, %d soft skills",
        len(hard_skills), len(process_skills), len(soft_skills),
    )

    merged_skills = hard_skills + process_skills + soft_skills

    # Проверка дублей
    seen_ids: set[str] = set()
    for skill in merged_skills:
        sid = skill.get("id")
        if not sid:
            raise ValueError("Encountered a skill without an id")
        if sid in seen_ids:
            raise ValueError(f"Duplicate skill id detected: {sid}")
        seen_ids.add(sid)

    logger.info("Merged %d unique skills", len(merged_skills))

    merged_meta = {
        "version": "3.1.0",
        "schema": "competency_etalon_schema_v2",
        "last_modified": "2026-05-23",
        "changelog": [
            "v3.0.0 — Объединён полный эталон из трёх частей",
            "v3.1.0 — Добавлены type, expected_min_level (Junior/Middle/Senior/Lead), "
            "нормализованы soft-индикаторы, добавлены LLM-промпты",
        ],
        "grades": ["Junior", "Middle", "Senior", "Lead"],
        "original_sources": {
            "hard": {
                "file": "etalon_hard_skills _v2.json",
                "version": hard_data.get("_meta", {}).get("version"),
                "schema":  hard_data.get("_meta", {}).get("schema"),
            },
            "process": {
                "file": "etalon_process_skills_v2.json",
                "version": process_data.get("_meta", {}).get("version"),
                "schema":  process_data.get("_meta", {}).get("schema"),
            },
            "soft": {
                "file": "etalon_sfia_soft_skills_v2.json",
                "version": soft_data.get("_meta", {}).get("version"),
                "schema":  soft_data.get("_meta", {}).get("schema"),
            },
        },
    }

    return {
        "_meta":   merged_meta,
        "version": merged_meta["version"],   # для совместимости с assessment_runner
        "skills":  merged_skills,
    }


def main() -> None:
    logger.info("Starting merge → %s", OUTPUT_PATH)
    output = build_output()
    with OUTPUT_PATH.open("w", encoding="utf-8") as fh:
        json.dump(output, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    logger.info("Successfully wrote %s", OUTPUT_PATH)

    # Краткая статистика
    skills = output["skills"]
    llm_count = sum(
        1
        for s in skills
        for lvl in s["levels"].values()
        for ind in lvl.get("indicators", [])
        if ind.get("data_source") == "llm_analysis"
    )
    hr_count = sum(
        1
        for s in skills
        for lvl in s["levels"].values()
        for ind in lvl.get("indicators", [])
        if ind.get("data_source") == "hr_interview"
    )
    logger.info(
        "Итого: %d навыков, %d LLM-индикаторов, %d HR-индикаторов",
        len(skills), llm_count, hr_count,
    )


if __name__ == "__main__":
    main()
