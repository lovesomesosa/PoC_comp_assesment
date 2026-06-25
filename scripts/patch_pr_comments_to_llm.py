# -*- coding: utf-8 -*-
"""
Конвертирует pr_comments-индикаторы без данных в llm_analysis
и добавляет llm_prompt для каждого.

Запуск: python scripts/patch_pr_comments_to_llm.py
"""
import json, sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).parent.parent

ETALON_PATH = ROOT / "config" / "etalon_full.json"
PROFILE_PATH = ROOT / "data" / "actual_profiles" / "employee_profile.json"

# Домен-контекст для каждого навыка → что писать в роли эксперта
SKILL_EXPERT = {
    "Docker":                           "контейнеризации и DevOps",
    "REST_API_Design":                  "проектированию REST API",
    "Redis_Caching":                    "кэшированию и Redis",
    "Git":                              "Git и code review",
    "CI_CD":                            "CI/CD и автоматизации",
    "Linux_and_System_Administration":  "Linux и системному администрированию",
    "OOP_and_Architecture_Patterns":    "ООП и архитектурным паттернам",
    "Testing":                          "тестированию программного обеспечения",
    "Microservices_and_Architecture":   "микросервисной архитектуре",
    "Code_Review_and_Technical_Communication": "code review и технической коммуникации",
    "Monitoring_and_Observability":     "мониторингу и observability",
    "pull_request_authoring":           "работе с Pull Request",
    "code_review_as_author":            "code review с позиции автора PR",
    "code_review_as_reviewer":          "code review с позиции ревьюера",
}

def make_prompt(ind_id: str, description: str, operator: str,
                threshold, skill_name: str) -> str:
    expert = SKILL_EXPERT.get(skill_name, "разработке программного обеспечения")

    # Формулируем ожидание понятно для LLM
    if isinstance(threshold, bool):
        expectation = "true (да)" if threshold else "false (нет)"
        score_hint  = f"score: true если условие выполнено, false если нет"
    elif isinstance(threshold, (int, float)):
        op_str = {">=": "не менее", "<=": "не более", ">": "более",
                  "<": "менее", "==": "ровно"}.get(operator, operator)
        expectation = f"{op_str} {threshold}"
        score_hint  = (f"score: true если выполнено условие «{operator} {threshold}», "
                       f"false если нет")
    else:
        expectation = str(threshold)
        score_hint  = "score: true если условие выполнено, false если нет"

    return (
        f"Ты — эксперт по {expert}. "
        f"Проанализируй следующие артефакты разработчика: "
        f"review-комментарии, описания PR и комментарии к задачам.\n\n"
        f"Оцени, выполнен ли индикатор: «{description}»\n"
        f"Ожидание: {expectation}\n\n"
        f"Артефакты:\n{{artifacts}}\n\n"
        f"Верни JSON:\n"
        f"{{\n"
        f'  "indicator_id": "{ind_id}",\n'
        f'  "score": true/false,\n'
        f'  "confidence": 0.0–1.0,\n'
        f'  "reasoning": "краткое объяснение с конкретными примерами из артефактов",\n'
        f'  "evidence_refs": ["PR#N", "комментарий: первые слова..."]\n'
        f"}}\n\n"
        f"({score_hint})"
    )


def main():
    etalon  = json.loads(ETALON_PATH.read_text(encoding="utf-8"))
    profile = json.loads(PROFILE_PATH.read_text(encoding="utf-8"))
    inds_actual = profile.get("indicators", {})

    converted = []
    skipped   = []

    for skill in etalon["skills"]:
        skill_name = skill["skill_name"]
        for lvl_key, lvl in skill.get("levels", {}).items():
            for ind in lvl.get("indicators", []):
                iid = ind["indicator_id"]
                if (ind.get("data_source") == "pr_comments"
                        and inds_actual.get(iid) is None):

                    ind["data_source"]   = "llm_analysis"
                    ind["artifacts_hint"] = "review"
                    ind["llm_prompt"]    = make_prompt(
                        iid,
                        ind.get("description", iid),
                        ind.get("operator", ">="),
                        ind.get("threshold", 1),
                        skill_name,
                    )
                    converted.append(iid)
                else:
                    if ind.get("data_source") == "pr_comments":
                        skipped.append(iid)

    ETALON_PATH.write_text(
        json.dumps(etalon, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print(f"Конвертировано: {len(converted)}")
    for iid in converted:
        print(f"  ✓ {iid}")
    print(f"\nПропущено (есть данные): {len(skipped)}")
    for iid in skipped:
        print(f"  - {iid}")


if __name__ == "__main__":
    main()
