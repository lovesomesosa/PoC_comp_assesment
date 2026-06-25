# -*- coding: utf-8 -*-
"""Вспомогательные утилиты: генерация PDF-отчёта."""
import io
import logging
from datetime import datetime
from typing import Any

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable,
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

logger = logging.getLogger(__name__)

# Цветовая палитра
COLOR_HEADER = colors.HexColor("#1a237e")
COLOR_ACCENT = colors.HexColor("#3949ab")
COLOR_MET = colors.HexColor("#2e7d32")
COLOR_BELOW = colors.HexColor("#c62828")
COLOR_ROW_ALT = colors.HexColor("#e8eaf6")
COLOR_BG_HEADER = colors.HexColor("#3949ab")

STATUS_LABELS = {
    "meets": "Соответствует",
    "below": "Ниже ожидаемого",
    "above": "Выше ожидаемого",
    "pending": "В ожидании",
    "running": "Выполняется",
    "completed": "Завершено",
    "failed": "Ошибка",
}


def _fmt_score(score: Any) -> str:
    if score is None:
        return "—"
    try:
        return f"{float(score) * 100:.1f}%"
    except (TypeError, ValueError):
        return str(score)


def _fmt_dt(dt: Any) -> str:
    if dt is None:
        return "—"
    if isinstance(dt, datetime):
        return dt.strftime("%d.%m.%Y")
    return str(dt)


def generate_pdf_report(assessment_data: dict) -> bytes:
    """Генерирует PDF-отчёт по результатам оценки.

    assessment_data — словарь с полями:
      user_full_name, user_username, expected_grade,
      period_start, period_end, evaluated_at,
      overall_score, status, skills (list of AssessmentSkillOut dicts),
      indicator_values (list of IndicatorValueOut dicts)
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
        topMargin=2.5 * cm,
        bottomMargin=2 * cm,
        title="Отчёт об оценке компетенций",
    )

    styles = getSampleStyleSheet()
    style_title = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        fontSize=18,
        textColor=COLOR_HEADER,
        spaceAfter=8,
        alignment=TA_CENTER,
    )
    style_h2 = ParagraphStyle(
        "ReportH2",
        parent=styles["Heading2"],
        fontSize=13,
        textColor=COLOR_ACCENT,
        spaceBefore=14,
        spaceAfter=4,
    )
    style_normal = ParagraphStyle(
        "ReportNormal",
        parent=styles["Normal"],
        fontSize=10,
        leading=14,
    )
    style_small = ParagraphStyle(
        "ReportSmall",
        parent=styles["Normal"],
        fontSize=8,
        leading=12,
        textColor=colors.gray,
    )

    elements = []

    # ── Заголовок ─────────────────────────────────────────────────────────────
    elements.append(Paragraph("Отчёт об оценке компетенций", style_title))
    elements.append(HRFlowable(width="100%", thickness=2, color=COLOR_ACCENT))
    elements.append(Spacer(1, 10))

    # ── Карточка сотрудника ───────────────────────────────────────────────────
    user_name = assessment_data.get("user_full_name") or assessment_data.get("user_username", "—")
    grade = assessment_data.get("expected_grade") or "—"
    p_start = _fmt_dt(assessment_data.get("period_start"))
    p_end = _fmt_dt(assessment_data.get("period_end"))
    ev_at = _fmt_dt(assessment_data.get("evaluated_at"))
    overall = _fmt_score(assessment_data.get("overall_score"))
    status_raw = assessment_data.get("status", "")
    status_label = STATUS_LABELS.get(status_raw, status_raw)

    info_data = [
        ["Сотрудник", user_name, "Грейд", grade],
        ["Период", f"{p_start} – {p_end}", "Дата оценки", ev_at],
        ["Статус", status_label, "Интегральный балл", overall],
    ]
    info_table = Table(info_data, colWidths=[3.5 * cm, 6.5 * cm, 3.5 * cm, 4 * cm])
    info_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), COLOR_ROW_ALT),
        ("BACKGROUND", (2, 0), (2, -1), COLOR_ROW_ALT),
        ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTNAME", (2, 0), (2, -1), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
    ]))
    elements.append(info_table)
    elements.append(Spacer(1, 16))

    # ── Таблица навыков ───────────────────────────────────────────────────────
    skills = assessment_data.get("skills", [])
    if skills:
        elements.append(Paragraph("Результаты по навыкам", style_h2))

        skill_header = ["Навык", "Тип", "Балл", "Выполнено / Ожидалось", "Статус"]
        skill_rows = [skill_header]
        for sk in skills:
            display = sk.get("display_name") or sk.get("skill_name") or sk.get("skill_id", "—")
            sk_type = sk.get("skill_type", "—")
            sk_score = _fmt_score(sk.get("skill_score"))
            met = sk.get("met_expected", 0) or 0
            total = sk.get("total_expected", 0) or 0
            sk_status = STATUS_LABELS.get(sk.get("status", ""), sk.get("status", "—"))
            skill_rows.append([display, sk_type, sk_score, f"{met} / {total}", sk_status])

        col_widths = [5.5 * cm, 2.5 * cm, 2 * cm, 4 * cm, 3.5 * cm]
        skill_table = Table(skill_rows, colWidths=col_widths, repeatRows=1)

        ts = TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), COLOR_BG_HEADER),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.lightgrey),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("ALIGN", (2, 0), (3, -1), "CENTER"),
        ])
        # Цветовая раскраска строк по статусу
        for i, sk in enumerate(skills, start=1):
            if sk.get("status") == "meets":
                ts.add("TEXTCOLOR", (4, i), (4, i), COLOR_MET)
            elif sk.get("status") == "below":
                ts.add("TEXTCOLOR", (4, i), (4, i), COLOR_BELOW)
            if i % 2 == 0:
                ts.add("BACKGROUND", (0, i), (-1, i), colors.HexColor("#f5f5f5"))

        skill_table.setStyle(ts)
        elements.append(skill_table)
        elements.append(Spacer(1, 16))

    # ── Детализация по индикаторам ────────────────────────────────────────────
    indicators = assessment_data.get("indicator_values", [])
    if indicators:
        elements.append(Paragraph("Детализация по индикаторам", style_h2))

        ind_header = ["Индикатор", "Источник", "Факт", "Выполнен", "Уверенность"]
        ind_rows = [ind_header]
        for ind in indicators:
            ind_id = ind.get("indicator_id", "—")
            src = ind.get("data_source") or "—"
            actual = str(ind.get("actual_value", "—"))
            if len(actual) > 30:
                actual = actual[:27] + "..."
            met_str = "Да" if ind.get("met") else "Нет"
            conf = ind.get("confidence")
            conf_str = f"{conf:.0%}" if conf is not None else "—"
            ind_rows.append([ind_id, src, actual, met_str, conf_str])

        ind_col_widths = [4.5 * cm, 3 * cm, 3.5 * cm, 2 * cm, 2.5 * cm]
        ind_table = Table(ind_rows, colWidths=ind_col_widths, repeatRows=1)
        ind_ts = TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), COLOR_BG_HEADER),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.lightgrey),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("LEFTPADDING", (0, 0), (-1, -1), 5),
            ("ALIGN", (3, 0), (4, -1), "CENTER"),
        ])
        for i, ind in enumerate(indicators, start=1):
            if ind.get("met"):
                ind_ts.add("TEXTCOLOR", (3, i), (3, i), COLOR_MET)
            else:
                ind_ts.add("TEXTCOLOR", (3, i), (3, i), COLOR_BELOW)
            if i % 2 == 0:
                ind_ts.add("BACKGROUND", (0, i), (-1, i), colors.HexColor("#f5f5f5"))

        ind_table.setStyle(ind_ts)
        elements.append(ind_table)

    # ── Футер ─────────────────────────────────────────────────────────────────
    elements.append(Spacer(1, 20))
    elements.append(HRFlowable(width="100%", thickness=1, color=colors.lightgrey))
    elements.append(Spacer(1, 6))
    generated = datetime.utcnow().strftime("%d.%m.%Y %H:%M UTC")
    elements.append(Paragraph(
        f"Сгенерировано: {generated} | Система оценки компетенций — Прототип v1.0",
        style_small,
    ))

    doc.build(elements)
    return buffer.getvalue()
