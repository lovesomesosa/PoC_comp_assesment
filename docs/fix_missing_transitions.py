# -*- coding: utf-8 -*-
"""
Точечная правка: добавляет конкретные переходы и выводы
для таблиц, у которых нет формальной ссылки «в таблице N».
"""
import re
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

DOCX_PATH = (
    r"e:\PNRPU\4year\diplom\project\assessment\profiles\prototype_ v1"
    r"\docs\ВКР_Батин_ПРАВКИ.docx"
)

# ─── Что добавить: num → (transition_before_caption | None, conclusion_after_table | None)
FIXES = {
    "1.14": (
        "Нефункциональные требования к разрабатываемой системе определены в таблице 1.14.",
        None,
    ),
    "2.3": (
        "Сравнительный анализ технологий серверной части по ключевым критериям "
        "представлен в таблице 2.3.",
        None,
    ),
    "2.4": (
        "Сравнение СУБД по критериям применимости к задачам системы оценки "
        "представлено в таблице 2.4.",
        None,
    ),
    "2.5": (
        "Сравнение подходов к проектированию API системы "
        "представлено в таблице 2.5.",
        None,
    ),
    "2.6": (
        "Сравнение подходов к ИИ-анализу текстовых данных "
        "представлено в таблице 2.6.",
        None,
    ),
    "2.9": (
        "Сценарий использования «Просмотр профиля специалиста» "
        "описан в таблице 2.9.",
        None,
    ),
    "2.10": (
        "Сценарий использования «Запуск оценки» описан в таблице 2.10.",
        None,
    ),
    "2.11": (
        "Сценарий использования «Импорт данных из GitHub» описан в таблице 2.11.",
        None,
    ),
    "2.12": (
        "Сценарий использования «Просмотр динамики компетенций» описан в таблице 2.12.",
        None,
    ),
    "2.13": (
        "Сценарий использования «Просмотр объяснения оценки» описан в таблице 2.13.",
        None,
    ),
    "2.14": (
        "Сценарий использования «Настройка параметров модели» описан в таблице 2.14.",
        None,
    ),
    "2.15": (
        "Сценарий использования «Управление справочником компетенций» описан в таблице 2.15.",
        None,
    ),
    "2.16": (
        "Сценарий использования «Формирование отчёта» описан в таблице 2.16.",
        None,
    ),
    "2.17": (
        "Данные, извлекаемые из Git-репозиториев в систему оценки, "
        "представлены в таблице 2.17.",
        None,
    ),
    "2.18": (
        "Данные, извлекаемые из BPM/task-tracking-систем, "
        "представлены в таблице 2.18.",
        None,
    ),
    "2.20": (
        "Структура базы данных из 19 таблиц, сгруппированных в пять "
        "логических блоков, представлена в таблице 2.20.",
        None,
    ),
    "2.21": (
        "Результаты нормализации базы данных до третьей нормальной формы "
        "представлены в таблице 2.21.",
        None,
    ),
    "2.23": (
        "Соответствие корпоративных грейдов уровням SFIA v9 "
        "установлено в таблице 2.23.",
        None,
    ),
    "2.25": (
        "Анализ всех 14 поведенческих факторов SFIA v9 и обоснование "
        "включения шести из них в модель представлены в таблице 2.25.",
        None,
    ),
    "3.5": (
        # Переход уже есть (без «в таблице 3.5») — добавим отдельный
        "Экраны пользовательского интерфейса прототипа с описанием "
        "компонентов каждого экрана приведены в таблице 3.5.",
        # Вывод отсутствует полностью
        "Реализованные шесть экранов покрывают полный пользовательский сценарий: "
        "от импорта данных из GitHub до просмотра детализированного объяснения оценки.",
    ),
    "3.7": (
        "Результаты верификации модели на синтетических данных "
        "представлены в таблице 3.7.",
        None,
    ),
    "3.11": (
        "Сравнительный анализ ключевых показателей процесса оценки "
        "«как есть» и «как будет» представлен в таблице 3.11.",
        None,
    ),
}

# ─── Утилиты ─────────────────────────────────────────────────────────────────

def _pt(el):
    return "".join(r.text or "" for r in el.iter(qn("w:t")))


def _make_para(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.line_spacing      = Pt(21)
    pf.space_before      = Pt(0)
    pf.space_after       = Pt(0)
    pf.first_line_indent = Cm(1.25)
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(14)
    rpr = run._r.get_or_add_rPr()
    rf = OxmlElement("w:rFonts")
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rf.set(qn(a), "Times New Roman")
    rpr.insert(0, rf)
    return p


def _has_ref(text, num):
    tl = text.lower()
    return ("таблице" in tl or "таблица" in tl) and num.lower() in tl


# ─── Основная функция ─────────────────────────────────────────────────────────

def fix(doc):
    body  = doc.element.body
    TBL   = qn("w:tbl")
    PAR   = qn("w:p")
    elems = [e for e in body if e.tag in (TBL, PAR)]

    added_tr = 0
    added_co = 0

    i = 0
    while i < len(elems):
        e = elems[i]
        if e.tag != TBL:
            i += 1
            continue

        # caption → num
        p1_text = _pt(elems[i - 1]) if i > 0 else ""
        m = re.match(r"Таблица\s+([\w.]+)\s+[–—-]", p1_text.strip())
        if not m:
            i += 1
            continue
        num = m.group(1)

        if num not in FIXES:
            i += 1
            continue

        trans_text, concl_text = FIXES[num]

        # Проверяем prev2 и prev3 на наличие ссылки
        p2_text = _pt(elems[i - 2]) if i > 1 else ""
        p3_text = _pt(elems[i - 3]) if i > 2 else ""
        already_has_ref = _has_ref(p2_text, num) or _has_ref(p3_text, num)

        # ── Добавляем переход если нужно ──────────────────────────────────
        if trans_text and not already_has_ref:
            caption_elem = elems[i - 1]   # параграф "Таблица N – ..."
            new_p = _make_para(doc, trans_text)
            # Вставляем перед caption
            idx = list(body).index(caption_elem)
            body.insert(idx, new_p._element)
            elems.insert(i - 1, new_p._element)
            i += 1   # сдвигаем т.к. добавили элемент
            added_tr += 1
            print(f"  [TRANSITION] {num}: добавлен")

        # ── Добавляем вывод если нужно ────────────────────────────────────
        if concl_text:
            # Пересчитываем i (мог сдвинуться)
            nxt_text = _pt(elems[i + 1]) if i + 1 < len(elems) else ""
            # Добавляем если следующий пустой или это заголовок
            need_concl = not nxt_text.strip() or re.match(r"^\d+[\.\s]", nxt_text.strip())
            if need_concl:
                new_p = _make_para(doc, concl_text)
                elems[i].addnext(new_p._element)
                elems.insert(i + 1, new_p._element)
                added_co += 1
                print(f"  [CONCLUSION] {num}: добавлен")

        i += 1

    return added_tr, added_co


def main():
    print(f"Открываю: {DOCX_PATH}")
    doc = Document(DOCX_PATH)
    tr, co = fix(doc)
    doc.save(DOCX_PATH)
    print(f"\nГотово: переходов +{tr}, выводов +{co}")
    print(f"Сохранено: {DOCX_PATH}")


if __name__ == "__main__":
    main()
