"""
generate_report.py — генерирует Markdown-отчёт по результатам оценки компетенций.

Читает:
    data/actual_profiles/evaluation_result.json  — skill_score, статусы, индикаторы
    data/actual_profiles/employee_profile.json   — llm_details (reasoning, evidence_refs)

Создаёт:
    data/reports/report.md

Структура отчёта:
    1. Шапка (сотрудник, грейд, период, балл + прогресс-бар)
    2. Сводная таблица навыков
    3. Детализация по каждому навыку (индикаторы + LLM-пояснения)
    4. Рекомендации (только для навыков со статусом "below")
"""

import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

from src.utils import load_json, ensure_dir  # noqa: E402

# ─── Пути ─────────────────────────────────────────────────────────────────────
RESULT_PATH  = ROOT / "data" / "actual_profiles" / "evaluation_result.json"
PROFILE_PATH = ROOT / "data" / "actual_profiles" / "employee_profile.json"
REPORT_PATH  = ROOT / "data" / "reports" / "report.md"


# ─── Утилиты форматирования ───────────────────────────────────────────────────

def _bar(score: float, width: int = 25) -> str:
    """ASCII-прогресс-бар: score ∈ [0, 1]."""
    filled = round(score * width)
    return "█" * filled + "░" * (width - filled)


def _badge(status: str) -> str:
    """Эмодзи-бейдж статуса навыка."""
    return "✅" if status == "meets" else "⚠️"


def _met_icon(met: bool) -> str:
    return "✅" if met else "❌"


def _fmt_threshold(threshold) -> str:
    """Форматирует порог индикатора для таблицы."""
    if isinstance(threshold, bool):
        return str(threshold)
    if isinstance(threshold, str):
        return f'"{threshold}"'
    return str(threshold)


def _fmt_value(value) -> str:
    """Форматирует фактическое значение из профиля."""
    if value is None:
        return "—"
    if isinstance(value, float):
        return f"{value:.1f}"
    return str(value)


def _fmt_op(op: str) -> str:
    """Нормализует символы операторов для Markdown."""
    # Оставляем юникодные ≥/≤ как есть — они корректно отображаются в Markdown
    return op


# ─── Секции отчёта ────────────────────────────────────────────────────────────

def section_header(result: dict) -> list[str]:
    """Шапка: имя сотрудника, грейд, период и визуализация общего балла."""
    score = result["overall_score"]
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    threshold = result.get("meets_threshold", 0.7)

    return [
        "# Отчёт об оценке компетенций",
        "",
        f"| Поле | Значение |",
        f"|------|----------|",
        f"| **Сотрудник** | {result['employee_name']} (`{result['employee_id']}`) |",
        f"| **Ожидаемый грейд** | {result['expected_grade']} |",
        f"| **Период оценки** | {result['period']['start']} — {result['period']['end']} |",
        f"| **Дата отчёта** | {today} |",
        "",
        "---",
        "",
        f"## Интегральный балл: **{score:.1f} / 100**",
        "",
        # Прогресс-бар даёт быстрое визуальное представление без графиков
        f"```",
        f"{_bar(score / 100)} {score:.1f}%",
        f"```",
        "",
        f"> **Формула:** `skill_score = min((met_expected + 0.5·met_next) / total_expected, 1.0)`  ",
        f"> Статус **«meets»** присваивается при `skill_score ≥ {threshold:.0%}`",
        "",
        "---",
        "",
    ]


def section_summary_table(skills: dict) -> list[str]:
    """Сводная таблица всех навыков с одной строкой на навык."""
    lines = [
        "## Сводная таблица навыков",
        "",
        "| Навык | Тип | Ожид. уровень | Выполнено | Skill Score | Статус |",
        "|-------|-----|:---:|:---:|:---:|:---:|",
    ]
    for _, s in skills.items():
        lvl = f"{s['expected_level']} ({s['expected_level_key']})"
        met = f"{s['met_expected']}/{s['total_expected']}"
        score = f"{s['skill_score']:.2f}"
        badge = _badge(s["status"])
        lines.append(
            f"| {s['display_name']} | `{s['type']}` | {lvl} | {met} | {score} | {badge} {s['status']} |"
        )
    lines += ["", "---", ""]
    return lines


def section_skill_detail(skill_id: str, s: dict, llm_details: dict) -> list[str]:
    """
    Детальная секция одного навыка:
        - Краткие метрики
        - Описание ожидаемого уровня
        - Таблица индикаторов (фактическое значение vs порог)
        - Сворачиваемые блоки с LLM-пояснениями
    """
    badge = _badge(s["status"])
    score_str = f"{s['skill_score']:.2f}"
    lvl_label = f"{s['expected_level']} ({s['expected_level_key']})"

    lines = [
        f"### {s['display_name']} (`{skill_id}`) — {score_str} {badge}",
        "",
        f"| Метрика | Значение |",
        f"|---------|----------|",
        f"| Тип навыка | `{s['type']}` |",
        f"| Ожидаемый уровень | {lvl_label} |",
        f"| Выполнено (expected) | **{s['met_expected']} / {s['total_expected']}** |",
    ]
    if s["met_next"] > 0:
        lines.append(f"| Выполнено (next, бонус ×0.5) | {s['met_next']} |")
    lines += [
        f"| skill\\_score | **{score_str}** |",
        f"| Статус | {badge} **{s['status']}** |",
        "",
    ]

    # Описание уровня из эталона помогает понять, что именно оценивается
    if s.get("expected_level_desc"):
        lines += [
            f"> *{s['expected_level_desc']}*",
            "",
        ]

    # Таблица индикаторов ожидаемого уровня
    lines += [
        "**Индикаторы ожидаемого уровня:**",
        "",
        "| Индикатор | Источник данных | Факт | Условие | Статус |",
        "|-----------|-----------------|:----:|:-------:|:------:|",
    ]
    for ind in s.get("indicators_detail", []):
        val = _fmt_value(ind["actual_value"])
        thr = _fmt_threshold(ind["threshold"])
        op  = _fmt_op(ind["operator"])
        icon = _met_icon(ind["met"])
        lines.append(
            f"| `{ind['indicator_id']}` | `{ind['data_source']}` "
            f"| {val} | {op} {thr} | {icon} |"
        )
    lines.append("")

    # LLM-пояснения для индикаторов с data_source == "llm_analysis"
    # Используем HTML <details> для сворачиваемых блоков (поддерживается GitHub Markdown)
    llm_inds = [
        ind for ind in s.get("indicators_detail", [])
        if ind["data_source"] == "llm_analysis" and ind["indicator_id"] in llm_details
    ]
    if llm_inds:
        lines.append("**LLM-анализ:**")
        lines.append("")
        for ind in llm_inds:
            detail = llm_details[ind["indicator_id"]]
            confidence = detail.get("confidence", 0)
            reasoning  = detail.get("reasoning", "нет обоснования")
            refs       = detail.get("evidence_refs", [])
            src_tag    = "заглушка" if detail.get("source") == "stub" else "GPT-4"
            icon = _met_icon(ind["met"])

            lines += [
                "<details>",
                f"<summary><code>{ind['indicator_id']}</code> {icon} "
                f"· уверенность: {confidence:.0%} · источник: {src_tag}</summary>",
                "",
                f"**Обоснование:** {reasoning}",
                "",
            ]
            if refs:
                lines += [f"**Артефакты:** {', '.join(refs)}", ""]
            lines += ["</details>", ""]

    return lines


def section_recommendations(skills: dict) -> list[str]:
    """
    Рекомендации по развитию для навыков со статусом "below".
    Сортируются по возрастанию skill_score — сначала самые критичные.
    """
    below = [(sid, s) for sid, s in skills.items() if s["status"] == "below"]

    if not below:
        return [
            "## Рекомендации",
            "",
            "Все навыки соответствуют ожидаемому грейду. 🎉",
            "",
        ]

    below.sort(key=lambda x: x[1]["skill_score"])

    lines = [
        "## Рекомендации",
        "",
        "Навыки, требующие развития (отсортированы по приоритету):",
        "",
    ]

    for _, s in below:
        # Цветовое кодирование приоритета по уровню skill_score
        if s["skill_score"] < 0.34:
            priority = "🔴 **Высокий приоритет**"
        elif s["skill_score"] < 0.67:
            priority = "🟡 **Средний приоритет**"
        else:
            priority = "🟢 **Низкий приоритет**"

        lines += [
            f"### {s['display_name']} — {priority}",
            "",
            f"skill\\_score = **{s['skill_score']:.2f}** "
            f"({s['met_expected']}/{s['total_expected']} индикаторов выполнено "
            f"на ожидаемом уровне {s['expected_level_key']})",
            "",
            "Невыполненные индикаторы:",
            "",
        ]

        unmet = [ind for ind in s.get("indicators_detail", []) if not ind["met"]]
        for ind in unmet:
            val = _fmt_value(ind["actual_value"])
            thr = _fmt_threshold(ind["threshold"])
            op  = _fmt_op(ind["operator"])
            lines.append(
                f"- **`{ind['indicator_id']}`** _(источник: {ind['data_source']})_  "
            )
            lines.append(
                f"  Факт: `{val}`, требуется: `{op} {thr}`"
            )
            # Добавляем описание индикатора из эталона для контекста
            if ind.get("description"):
                lines.append(f"  > {ind['description']}")
            lines.append("")

    return lines


# ─── Точка входа ──────────────────────────────────────────────────────────────

def main():
    """Формирует report.md из evaluation_result.json и employee_profile.json."""
    print("[generate_report] Загрузка результатов оценки...")

    if not RESULT_PATH.exists():
        print(f"[generate_report] ОШИБКА: файл не найден: {RESULT_PATH}")
        print("  Сначала запустите evaluate.py.")
        return
    if not PROFILE_PATH.exists():
        print(f"[generate_report] ОШИБКА: профиль не найден: {PROFILE_PATH}")
        return

    result      = load_json(str(RESULT_PATH))
    profile     = load_json(str(PROFILE_PATH))
    llm_details = profile.get("llm_details", {})
    skills      = result.get("skills", {})

    print("[generate_report] Формирование Markdown-отчёта...")

    report_lines: list[str] = []

    # 1. Шапка с интегральным баллом
    report_lines += section_header(result)

    # 2. Сводная таблица
    report_lines += section_summary_table(skills)

    # 3. Детализация по каждому навыку
    report_lines += ["## Детальный разбор навыков", ""]
    for skill_id, skill_data in skills.items():
        report_lines += section_skill_detail(skill_id, skill_data, llm_details)

    report_lines += ["---", ""]

    # 4. Рекомендации
    report_lines += section_recommendations(skills)

    # Подпись с датой оценки
    evaluated_at = result.get("evaluated_at", "—")
    report_lines += [
        "---",
        "",
        f"*Отчёт сгенерирован автоматически · дата оценки: `{evaluated_at}`*",
    ]

    # Сохраняем отчёт
    ensure_dir(str(REPORT_PATH.parent))
    REPORT_PATH.write_text("\n".join(report_lines), encoding="utf-8")
    print(f"[generate_report] Отчёт сохранён: {REPORT_PATH}")
    print(f"[generate_report] Размер отчёта: {len(report_lines)} строк\n")


if __name__ == "__main__":
    main()
