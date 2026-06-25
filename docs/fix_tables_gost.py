# -*- coding: utf-8 -*-
"""
Приводит все содержательные таблицы ВКР_Батин_ПРАВКИ.docx к ГОСТ 7.32-2017:
  - Строка заголовка: заливка D9D9D9, жирный шрифт, выравнивание по центру,
                      Times New Roman 12pt, чёрный цвет текста
  - Строки данных:    без заливки (белый фон), выравнивание влево,
                      Times New Roman 12pt, чёрный цвет текста
  - Границы ячеек:   сетка «Table Grid»

Запуск:  python docs/fix_tables_gost.py
Выход:   docs/ВКР_Батин_ПРАВКИ.docx (перезаписывается)
"""

from copy import deepcopy
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

DOCX_PATH = (
    r"e:\PNRPU\4year\diplom\project\assessment\profiles\prototype_ v1"
    r"\docs\ВКР_Батин_ПРАВКИ.docx"
)

# Первые N таблиц — служебные (подписи, задание, календарь), не трогаем
SKIP_FIRST = 4

# Цвет заливки заголовка по ГОСТ
HEADER_FILL = "D9D9D9"
# Шрифт внутри таблиц
TABLE_FONT  = "Times New Roman"
TABLE_SIZE  = Pt(12)


# ─── Низкоуровневые XML-помощники ─────────────────────────────────────────────

def _set_cell_shading(cell, fill: str):
    """Устанавливает цвет заливки ячейки через w:shd."""
    tc   = cell._tc
    tcPr = tc.get_or_add_tcPr()
    # Удаляем старый w:shd, если есть
    for old in tcPr.findall(qn("w:shd")):
        tcPr.remove(old)
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"),   "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"),  fill)
    tcPr.append(shd)


def _clear_cell_shading(cell):
    """Убирает заливку ячейки (белый фон)."""
    tc   = cell._tc
    tcPr = tc.get_or_add_tcPr()
    for old in tcPr.findall(qn("w:shd")):
        tcPr.remove(old)
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"),   "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"),  "FFFFFF")
    tcPr.append(shd)


def _set_run_font(run, bold: bool = False, color_rgb: str = "000000"):
    """Устанавливает шрифт, размер, жирность и цвет текста для run."""
    run.font.name  = TABLE_FONT
    run.font.size  = TABLE_SIZE
    run.bold       = bold

    # Цвет символов
    rpr = run._r.get_or_add_rPr()
    # Убираем старый w:color
    for old in rpr.findall(qn("w:color")):
        rpr.remove(old)
    clr = OxmlElement("w:color")
    clr.set(qn("w:val"), color_rgb)
    rpr.append(clr)

    # Явный шрифт через rFonts (для кириллицы)
    for old in rpr.findall(qn("w:rFonts")):
        rpr.remove(old)
    rf = OxmlElement("w:rFonts")
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rf.set(qn(attr), TABLE_FONT)
    rpr.insert(0, rf)

    # Убираем наследованный highlight / shading прогона
    for tag in ("w:highlight", "w:shd"):
        for old in rpr.findall(qn(tag)):
            rpr.remove(old)


def _set_para_align(para, align):
    """Устанавливает выравнивание абзаца и убирает первую строку отступа."""
    para.alignment = align
    pf = para.paragraph_format
    pf.first_line_indent = Pt(0)
    pf.left_indent       = Pt(0)
    # Межстрочный: 14pt в таблицах (плотнее)
    pf.line_spacing = Pt(14)
    pf.space_before = Pt(1)
    pf.space_after  = Pt(1)


def _force_cell_font(cell, bold: bool, align, color: str = "000000"):
    """Принудительно форматирует все абзацы и run-ы в ячейке."""
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    for para in cell.paragraphs:
        _set_para_align(para, align)
        # Форматируем существующие run-ы
        for run in para.runs:
            _set_run_font(run, bold=bold, color_rgb=color)
        # Если run-ов нет — форматируем rPr абзаца (для пустых ячеек)
        if not para.runs:
            pPr = para._p.get_or_add_pPr()
            rPr = pPr.find(qn("w:rPr"))
            if rPr is None:
                rPr = OxmlElement("w:rPr")
                pPr.append(rPr)
            # bold
            b_el = rPr.find(qn("w:b"))
            if bold:
                if b_el is None:
                    b_el = OxmlElement("w:b")
                    rPr.insert(0, b_el)
            else:
                if b_el is not None:
                    rPr.remove(b_el)


def _is_content_table(table) -> bool:
    """Эвристика: служебные таблицы (подписи) обычно имеют 1–3 столбца
    и первая ячейка пустая или содержит «Студент», «Руководитель» и т.п."""
    if len(table.rows) == 0:
        return False
    first_text = table.rows[0].cells[0].text.strip().lower()
    service_keywords = ("студент", "руководитель", "консультант",
                        "зав.", "наименование этапа", "задание получил")
    return not any(kw in first_text for kw in service_keywords)


# ─── Основная функция ─────────────────────────────────────────────────────────

def fix_tables(doc: Document) -> int:
    """Приводит все содержательные таблицы к ГОСТ. Возвращает кол-во изменённых."""
    fixed = 0

    for ti, table in enumerate(doc.tables):
        # Пропускаем служебные таблицы в начале документа
        if ti < SKIP_FIRST:
            continue
        if not _is_content_table(table):
            continue

        # Устанавливаем стиль «Table Grid» (сплошная сетка)
        table.style = doc.styles["Table Grid"]

        for ri, row in enumerate(table.rows):
            is_header = (ri == 0)

            for cell in row.cells:
                if is_header:
                    _set_cell_shading(cell, HEADER_FILL)
                    _force_cell_font(cell, bold=True,
                                     align=WD_ALIGN_PARAGRAPH.CENTER,
                                     color="000000")
                else:
                    _clear_cell_shading(cell)
                    _force_cell_font(cell, bold=False,
                                     align=WD_ALIGN_PARAGRAPH.LEFT,
                                     color="000000")

        fixed += 1

    return fixed


# ─── Запуск ───────────────────────────────────────────────────────────────────

def main():
    print(f"Открываю: {DOCX_PATH}")
    doc = Document(DOCX_PATH)

    total  = len(doc.tables)
    fixed  = fix_tables(doc)

    doc.save(DOCX_PATH)
    print(f"Готово. Таблиц всего: {total}, исправлено: {fixed}")
    print(f"Сохранено: {DOCX_PATH}")


if __name__ == "__main__":
    main()
