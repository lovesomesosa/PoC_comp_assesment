# -*- coding: utf-8 -*-
"""
Конвертирует все soft-skill индикаторы с data_source=hr_interview
в data_source=llm_analysis, добавляя llm_prompt и artifacts_hint.

Запуск: python scripts/convert_soft_skills_to_llm.py
"""
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).parent.parent
ETALON_PATH = ROOT / "config" / "etalon_full.json"

# Артефакты, которые собираются для каждого soft skill.
# LLM получает их конкатенацию как поле {artifacts}.
SKILL_ARTIFACTS = {
    "soft_communication":        "review",   # PR descriptions + review comments
    "soft_collaboration":        "review",   # review comments (author + reviewer)
    "soft_decision_making":      "review",   # PR descriptions with reasoning + BPM tasks
    "soft_leadership":           "review",   # review comments helping others + BPM tasks
    "soft_learning":             "review",   # PR descriptions + commit patterns + BPM tasks
    "soft_creativity":           "review",   # PR descriptions with novel approaches
}

# Эксперт-роль и фокус оценки для каждого навыка
SKILL_EXPERT = {
    "soft_communication":   ("технической коммуникации в командной разработке",
                             "качество письменной коммуникации: PR-описания, commit-сообщения, "
                             "комментарии к code review"),
    "soft_collaboration":   ("командному взаимодействию в разработке ПО",
                             "качество сотрудничества: участие в code review, реакция на замечания, "
                             "помощь коллегам"),
    "soft_decision_making": ("принятию технических решений",
                             "обоснованность решений: формулировка альтернатив, документирование "
                             "выбора, ссылки на прецеденты"),
    "soft_leadership":      ("лидерству и наставничеству в командах разработки",
                             "лидерское поведение: инициатива, ownership задач, передача знаний, "
                             "конструктивная обратная связь"),
    "soft_learning":        ("профессиональному развитию разработчиков",
                             "обучаемость: применение новых знаний в коде, освоение незнакомых "
                             "технологий, обратная связь от ментора"),
    "soft_creativity":      ("инновациям и творческому мышлению в разработке",
                             "нестандартные решения: предложения по улучшению, рассмотрение "
                             "нескольких подходов, внедрение новых практик"),
}


def make_soft_prompt(ind_id: str, description: str, operator: str,
                     threshold, skill_id: str) -> str:
    expert_domain, focus = SKILL_EXPERT.get(
        skill_id,
        ("командной разработке программного обеспечения", "поведение разработчика")
    )

    if isinstance(threshold, bool):
        expectation = "да (true)" if threshold else "нет (false)"
        score_hint = "score: true если поведение наблюдается, false если нет"
    else:
        op_str = {">=": "не менее", "<=": "не более", ">": "более",
                  "<": "менее", "==": "ровно"}.get(str(operator), str(operator))
        expectation = f"{op_str} {threshold}"
        score_hint = f"score: true если выполнено условие «{operator} {threshold}», false если нет"

    return (
        f"Ты — эксперт по {expert_domain}. "
        f"Твоя задача — оценить поведенческий индикатор разработчика.\n\n"
        f"Фокус анализа: {focus}.\n\n"
        f"Индикатор: «{description}»\n"
        f"Ожидание: {expectation}\n\n"
        f"Проанализируй следующие артефакты разработчика:\n"
        f"— описания Pull Request (что изменено, почему, как проверить)\n"
        f"— комментарии к code review (оставленные и полученные)\n"
        f"— описания задач и комментарии в BPM-системе\n"
        f"— сообщения коммитов\n\n"
        f"Артефакты:\n{{artifacts}}\n\n"
        f"Верни JSON:\n"
        f"{{\n"
        f'  "indicator_id": "{ind_id}",\n'
        f'  "score": true/false,\n'
        f'  "confidence": 0.0–1.0,\n'
        f'  "reasoning": "объяснение с конкретными примерами из артефактов",\n'
        f'  "evidence_refs": ["PR#N: первые слова...", "задача GH-N: ..."]\n'
        f"}}\n\n"
        f"({score_hint})\n"
        f"Если артефактов недостаточно для уверенной оценки — укажи confidence < 0.4 "
        f"и объясни, каких данных не хватает."
    )


def main():
    etalon = json.loads(ETALON_PATH.read_text(encoding="utf-8"))

    converted = []
    skipped = []

    for skill in etalon["skills"]:
        if skill.get("type") != "soft":
            continue

        skill_id = skill["id"]
        artifacts_hint = SKILL_ARTIFACTS.get(skill_id, "review")

        for lvl_key, lvl in skill.get("levels", {}).items():
            for ind in lvl.get("indicators", []):
                if ind.get("data_source") != "hr_interview":
                    skipped.append(ind["indicator_id"])
                    continue

                ind["data_source"]    = "llm_analysis"
                ind["artifacts_hint"] = artifacts_hint
                ind["llm_prompt"]     = make_soft_prompt(
                    ind["indicator_id"],
                    ind.get("description", ind["indicator_id"]),
                    ind.get("operator", "=="),
                    ind.get("threshold", True),
                    skill_id,
                )
                # Убираем hr_probe — больше не нужен без интервью
                ind.pop("hr_probe", None)
                converted.append(ind["indicator_id"])

    ETALON_PATH.write_text(
        json.dumps(etalon, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print(f"Конвертировано: {len(converted)}")
    for iid in converted[:10]:
        print(f"  ✓ {iid}")
    if len(converted) > 10:
        print(f"  ... и ещё {len(converted) - 10}")
    print(f"\nПропущено (уже llm_analysis или другой источник): {len(skipped)}")


if __name__ == "__main__":
    main()
