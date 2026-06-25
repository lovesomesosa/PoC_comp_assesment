# -*- coding: utf-8 -*-
"""Добавляет раздел 3.8 в ВКР_Раздел_3.docx (ГОСТ 7.32-2017)."""
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

DOCX_PATH = (
    r"e:\PNRPU\4year\diplom\project\assessment\profiles\prototype_ v1"
    r"\docs\ВКР_Раздел_3.docx"
)

# ─── Утилиты ────────────────────────────────────────────────────────────────

def _font(run, name="Times New Roman"):
    rpr = run._r.get_or_add_rPr()
    rf = OxmlElement("w:rFonts")
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rf.set(qn(a), name)
    rpr.insert(0, rf)


def bp(doc, text="", bold=False, italic=False,
       align=WD_ALIGN_PARAGRAPH.JUSTIFY,
       fi=True, sb=0, sa=0, sz=14):
    pp = doc.add_paragraph()
    pp.alignment = align
    f = pp.paragraph_format
    f.line_spacing = Pt(21)
    f.space_before = Pt(sb)
    f.space_after  = Pt(sa)
    f.first_line_indent = Cm(1.25) if fi else Cm(0)
    if text:
        r = pp.add_run(text)
        r.font.name = "Times New Roman"
        r.font.size = Pt(sz)
        r.bold = bold
        r.italic = italic
        _font(r)
    return pp


def ar(para, text, bold=False, italic=False, sz=14):
    r = para.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(sz)
    r.bold = bold; r.italic = italic
    _font(r)
    return r


def h(doc, text, sb=8):
    return bp(doc, text, bold=True,
              align=WD_ALIGN_PARAGRAPH.LEFT, fi=False, sb=sb, sa=3)


def p(doc, text, fi=True, sz=14):
    return bp(doc, text, fi=fi, sz=sz)


def code_block(doc, lines):
    for line in lines:
        pp = doc.add_paragraph()
        pp.alignment = WD_ALIGN_PARAGRAPH.LEFT
        f = pp.paragraph_format
        f.line_spacing = Pt(16)
        f.space_before = Pt(0)
        f.space_after  = Pt(0)
        f.first_line_indent = Cm(0)
        f.left_indent = Cm(1.0)
        r = pp.add_run(line)
        r.font.name = "Courier New"
        r.font.size = Pt(11)
        rpr = r._r.get_or_add_rPr()
        rf = OxmlElement("w:rFonts")
        for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            rf.set(qn(a), "Courier New")
        rpr.insert(0, rf)


def tbl(doc, headers, rows, cap, num, cw=None, fs=11):
    c = bp(doc, f"Таблица {num} – {cap}",
           align=WD_ALIGN_PARAGRAPH.LEFT, fi=False, sb=6, sa=2)
    for r in c.runs:
        r.font.size = Pt(12)

    t = doc.add_table(rows=1 + len(rows), cols=len(headers))
    t.style = "Table Grid"
    if cw:
        for i, w in enumerate(cw):
            for row in t.rows:
                row.cells[i].width = Cm(w)

    hc = t.rows[0].cells
    for i, hh in enumerate(headers):
        hc[i].text = hh
        hc[i].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        for pp2 in hc[i].paragraphs:
            pp2.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for r in pp2.runs:
                r.font.name = "Times New Roman"
                r.font.size = Pt(fs)
                r.bold = True
                _font(r)

    for ri, row_data in enumerate(rows):
        rc = t.rows[ri + 1].cells
        for ci, val in enumerate(row_data):
            rc[ci].text = str(val)
            rc[ci].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            al = (WD_ALIGN_PARAGRAPH.CENTER
                  if ci == 0 else WD_ALIGN_PARAGRAPH.LEFT)
            for pp2 in rc[ci].paragraphs:
                pp2.alignment = al
                for r in pp2.runs:
                    r.font.name = "Times New Roman"
                    r.font.size = Pt(fs)
                    _font(r)
    return t


# ─── Основная функция ────────────────────────────────────────────────────────

def build_section_3_8(doc):

    h(doc, "3.8 Алгоритм оценки компетенции (evaluate_skill)", sb=12)

    p(doc,
      "Центральным вычислительным элементом системы является функция evaluate_skill(), "
      "реализованная в модуле src/evaluate.py. Данная функция принимает на вход "
      "описание компетенции из эталонного профиля, фактические значения индикаторов "
      "разработчика и ожидаемый грейд, а возвращает детализированный результат с "
      "непрерывным баллом skill_score. Настоящий подраздел описывает пошаговую логику "
      "алгоритма, семантику вспомогательной функции check_indicator(), "
      "формулу итогового балла и верифицирует алгоритм на конкретном примере.")

    # ── 3.8.1 ───────────────────────────────────────────────────────────────
    h(doc, "3.8.1 Входные данные и общая структура алгоритма")

    p(doc,
      "Функция evaluate_skill() принимает три аргумента: skill — словарь, "
      "описывающий компетенцию (поля id, skill_name, expected_min_level, levels, type); "
      "indicators — плоский словарь {indicator_id: value} фактического профиля "
      "разработчика; grade — строка, обозначающая ожидаемый грейд "
      "(«Junior», «Middle», «Senior», «Lead»). Функция возвращает None, если для "
      "данного грейда не определён ожидаемый уровень в эталоне (компетенция не "
      "оценивается для данного грейда), иначе — словарь с результатом.")

    p(doc, "Алгоритм состоит из пяти последовательных шагов:")

    steps = [
        ("1", "Определение expected_num",
         "Из поля expected_min_level компетенции извлекается числовой ожидаемый уровень "
         "для переданного грейда. Например, для hard_python и Middle: expected_num = 3."),
        ("2", "Поиск expected_key",
         "В словаре levels компетенции ищется ключ, числовое значение которого совпадает "
         "с expected_num. Функция get_expected_key() поддерживает два формата ключей: "
         "числовые (\"2\", \"3\", \"4\") и именованные (\"Junior\", \"Middle\", \"Senior\")."),
        ("3", "Подсчёт met_expected",
         "Для каждого индикатора ожидаемого уровня вызывается check_indicator(), "
         "которая проверяет, выполнено ли условие. Суммируется количество "
         "выполненных индикаторов: met_expected ∈ [0, total_expected]."),
        ("4", "Подсчёт met_next (бонус)",
         "Определяется следующий уровень (get_next_key()). Если он существует в "
         "эталоне, подсчитывается количество выполненных индикаторов следующего уровня: "
         "met_next ∈ [0, total_next]. Если следующего уровня нет — met_next = 0."),
        ("5", "Вычисление skill_score",
         "Применяется непрерывная формула: "
         "skill_score = min((met_expected + 0.5 × met_next) / total_expected, 1.0). "
         "Результат ограничивается значением 1.0 (clamp). "
         "Статус: «meets» если skill_score ≥ 0.7, иначе «below»."),
    ]

    tbl(doc,
        ["Шаг", "Наименование", "Описание"],
        steps,
        "Шаги алгоритма evaluate_skill()",
        "3.25",
        cw=[0.8, 4.0, 11.2],
        fs=11)

    # ── 3.8.2 ───────────────────────────────────────────────────────────────
    h(doc, "3.8.2 Формула непрерывной оценки компетенции")

    p(doc,
      "В настоящей работе предложена непрерывная (continuous) формула оценки "
      "компетенции, отличающаяся от бинарного подхода «выполнено / не выполнено». "
      "Формула:")

    # Формульный блок
    formula_p = bp(doc, fi=False, sb=4, sa=4,
                   align=WD_ALIGN_PARAGRAPH.CENTER)
    formula_p.paragraph_format.first_line_indent = Cm(0)
    ar(formula_p,
       "skill_score = min( (met_expected + 0.5 × met_next) / total_expected , 1.0 )",
       bold=True, sz=13)

    terms = [
        ("met_expected",
         "Количество выполненных индикаторов ожидаемого уровня",
         "Целое число [0, total_expected]",
         "Основной сигнал: насколько разработчик соответствует ожидаемому уровню грейда"),
        ("total_expected",
         "Общее число индикаторов ожидаемого уровня",
         "Целое число ≥ 1",
         "Знаменатель нормировки; задаётся конфигурацией эталона для каждого уровня"),
        ("met_next",
         "Количество выполненных индикаторов следующего уровня",
         "Целое число [0, total_next]",
         "Бонусный сигнал: разработчик уже демонстрирует компетенции следующего грейда"),
        ("0.5",
         "Весовой коэффициент бонуса",
         "Константа",
         "Гарантирует, что бонус не компенсирует невыполнение ожидаемого уровня: "
         "даже при met_next = total_next и met_expected = 0 формула даёт "
         "0.5 × total_next / total_expected ≤ 0.5 × 1 = 0.5 < 0.7 = порога 'meets'"),
        ("min(..., 1.0)",
         "Ограничение результата",
         "Clamp до [0, 1]",
         "Предотвращает выход балла за пределы шкалы при большом met_next"),
    ]

    tbl(doc,
        ["Обозначение", "Смысл", "Тип / диапазон", "Роль в формуле"],
        terms,
        "Семантика членов формулы оценки компетенции",
        "3.26",
        cw=[3.5, 4.5, 3.0, 5.0],
        fs=10)

    p(doc,
      "Непрерывная шкала [0, 1] предпочтительна перед бинарной по ряду причин. "
      "Во-первых, она позволяет ранжировать разработчиков, демонстрирующих частичное "
      "выполнение компетенции. Во-вторых, бонусный член 0.5 × met_next "
      "стимулирует развитие сверх ожидаемого уровня, не создавая при этом "
      "«отличников» из тех, кто не дотянул до baseline. В-третьих, пороговое "
      "значение MEETS_THRESHOLD = 0.7 осознанно установлено ниже 1.0: допускается, "
      "что разработчик выполняет не все, но большинство индикаторов уровня "
      "(соответствует реальному производственному контексту, где редко существует "
      "специалист, идеально удовлетворяющий всем формальным критериям).")

    # ── 3.8.3 ───────────────────────────────────────────────────────────────
    h(doc, "3.8.3 Функция check_indicator()")

    p(doc,
      "Вспомогательная функция check_indicator(indicator, actual_indicators) "
      "выполняет атомарную проверку: выполнен ли конкретный индикатор. "
      "Функция обрабатывает три типа порогов и пять операторов сравнения.")

    p(doc,
      "Порядок обработки типов порога (threshold):")

    check_rows = [
        ("bool",
         "isinstance(threshold, bool)",
         "«===»",
         "bool(actual) == threshold",
         "Наличие/отсутствие файла, флаги (py_has_async, docker_multistage)",
         "py_has_async: threshold=True, actual=True → met=True"),
        ("str",
         "isinstance(threshold, str)",
         "«===»",
         "str(actual) == threshold",
         "HR-ответы yes/no (hr_interview, survey)",
         "CP-J-1: threshold='yes', actual='yes' → met=True"),
        ("число",
         "иначе (int / float)",
         "==, >=, <=, >, <",
         "float(actual) op float(threshold)",
         "Числовые пороги (ratios, counts, медианы)",
         "commit_conventional_ratio: threshold=80, op='>=', actual=87.5 → met=True"),
    ]

    tbl(doc,
        ["Тип порога", "Условие", "Оператор", "Проверка", "Применение", "Пример"],
        check_rows,
        "Логика функции check_indicator() по типам порога",
        "3.27",
        cw=[2.0, 3.5, 2.0, 3.5, 3.5, 3.5],
        fs=10)

    p(doc,
      "При отсутствии indicator_id в словаре actual_indicators функция возвращает "
      "False: неизмеренный индикатор считается невыполненным. Это консервативный "
      "подход: система не приписывает компетенцию при неполноте данных. "
      "Если тип actual не совместим с float-преобразованием при числовом пороге, "
      "выполняется прямое сравнение actual == threshold.")

    # ── 3.8.4 ───────────────────────────────────────────────────────────────
    h(doc, "3.8.4 Интегральный балл и статус компетенции")

    p(doc,
      "После вычисления skill_score каждой компетенции назначается статус: "
      "«meets» (выполнено), если skill_score ≥ MEETS_THRESHOLD = 0.7; "
      "«below» (ниже ожиданий), если skill_score < 0.7. Пороговое значение 0.7 "
      "соответствует выполнению не менее 70 % индикаторов ожидаемого уровня с "
      "возможным частичным бонусом за следующий уровень.")

    p(doc,
      "Интегральный балл разработчика вычисляется MatchingAgent'ом как "
      "равновзвешенное среднеарифметическое skill_score по всем N компетенциям, "
      "умноженное на 100 для перевода в процентную шкалу:")

    formula2_p = bp(doc, fi=False, sb=4, sa=4,
                    align=WD_ALIGN_PARAGRAPH.CENTER)
    formula2_p.paragraph_format.first_line_indent = Cm(0)
    ar(formula2_p,
       "overall_score = ( Σ skill_scoreᵢ / N ) × 100 ,  i = 1..N (N = 29)",
       bold=True, sz=13)

    p(doc,
      "Равновзвешенная агрегация принята вместо взвешенной намеренно: "
      "отсутствие заранее установленных весов компетенций обеспечивает универсальность "
      "модели и не навязывает субъективную иерархию важности. Приоритеты компетенций "
      "при найме устанавливаются работодателем на уровне интерпретации результата, "
      "а не жёстко фиксируются в формуле оценки.")

    # ── 3.8.5 ───────────────────────────────────────────────────────────────
    h(doc, "3.8.5 Верификационный пример расчёта")

    p(doc,
      "Рассмотрим вычисление skill_score для компетенции «Python Development» "
      "(hard_python) при оценке разработчика категории Middle "
      "(expected_min_level = 3). Ожидаемый уровень — «3», следующий — «4».")

    p(doc, "Индикаторы ожидаемого уровня (уровень 3, total_expected = 5):")

    ind_example = [
        ("py_has_async",
         "===", "True (bool)", "git_ast",
         "True",
         "bool(True) == True", "True", "+"),
        ("py_has_tests_pytest",
         "===", "True (bool)", "git_files",
         "True",
         "bool(True) == True", "True", "+"),
        ("py_has_pydantic",
         "===", "True (bool)", "git_ast",
         "True",
         "bool(True) == True", "True", "+"),
        ("py_type_hints_ratio",
         "≥", "80 (число)", "git_ast",
         "65.0",
         "65.0 ≥ 80 = False", "False", "−"),
        ("py_arch_comments",
         ">=", "1 (число)", "pr_comments",
         "2",
         "2.0 ≥ 1.0 = True", "True", "+"),
    ]

    tbl(doc,
        ["indicator_id", "Op", "Порог", "Источник",
         "Факт. значение", "Проверка", "met", ""],
        ind_example,
        "Проверка индикаторов уровня 3 (Middle) для компетенции hard_python",
        "3.28",
        cw=[3.5, 0.8, 2.0, 2.0, 2.5, 3.5, 1.0, 0.7],
        fs=10)

    p(doc,
      "met_expected = 4 (выполнено 4 из 5 индикаторов).")

    p(doc, "Индикаторы следующего уровня (уровень 4, total_next = 4):")

    next_example = [
        ("py_clean_arch_structure",
         "===", "True", "False", "False", "−"),
        ("py_perf_profiling",
         "===", "True", "False", "False", "−"),
        ("py_arch_reviews",
         ">=", "5", "2", "False", "−"),
        ("py_custom_middleware",
         "===", "True", "True", "True", "+"),
    ]

    tbl(doc,
        ["indicator_id", "Op", "Порог", "Факт. значение", "met", ""],
        next_example,
        "Проверка индикаторов уровня 4 (Senior) — бонус для hard_python",
        "3.29",
        cw=[4.5, 0.8, 1.5, 3.5, 1.2, 0.5],
        fs=10)

    p(doc, "met_next = 1 (выполнен 1 из 4 индикаторов следующего уровня).")

    p(doc, "Расчёт skill_score:")

    formula3_p = bp(doc, fi=False, sb=4, sa=4,
                    align=WD_ALIGN_PARAGRAPH.CENTER)
    formula3_p.paragraph_format.first_line_indent = Cm(0)
    ar(formula3_p,
       "skill_score = min( (4 + 0.5 × 1) / 5 , 1.0 ) = min(4.5 / 5, 1.0) = min(0.900, 1.0) = 0.900",
       bold=True, sz=13)

    p(doc,
      "Статус: «meets» (0.900 ≥ 0.700). Компетенция «Python Development» на уровне Middle "
      "засчитана. Разработчик выполнил базовые требования уровня 3 и частично продемонстрировал "
      "компетенции уровня 4, что отражает балл выше 0.7 при отсутствии полного соответствия "
      "ожидаемому уровню.")

    p(doc,
      "Аналогичный расчёт выполняется для всех 29 компетенций. Итоговый overall_score "
      "вычисляется как среднеарифметическое всех skill_score × 100. Для верификации "
      "корректности расчёта на четырёх синтетических датасетах (Junior, Middle, Senior, Lead) "
      "см. раздел 3.9.")

    # ── 3.8.6 ───────────────────────────────────────────────────────────────
    h(doc, "3.8.6 Итоги алгоритма оценки")

    p(doc,
      "В настоящем подразделе описан алгоритм evaluate_skill() — центральный "
      "вычислительный элемент системы оценки компетенций. Алгоритм реализует "
      "непрерывную пятишаговую процедуру: определение ожидаемого уровня по грейду, "
      "поиск соответствующего ключа в эталоне, проверку индикаторов ожидаемого уровня, "
      "вычисление бонуса за следующий уровень и применение формулы "
      "skill_score = min((met_expected + 0.5 × met_next) / total_expected, 1.0).")

    p(doc,
      "Функция check_indicator() обеспечивает корректную обработку трёх типов порогов "
      "(bool, str, число) и пяти операторов сравнения, что делает алгоритм применимым "
      "ко всем 531 индикатору трёх блоков компетенций без специальной обработки "
      "отдельных случаев. Итоговый балл overall_score (0–100) вычисляется как "
      "равновзвешенное среднее skill_score по 29 компетенциям.")

    # ── Список источников ───────────────────────────────────────────────────
    h(doc, "Источники к разделу 3.8", sb=10)

    refs = [
        ("73", "Rumsfeld D. Known and Unknown: A Memoir. – New York: Sentinel, 2011. – 815 p. "
               "(концепция «известных неизвестных» применительно к отсутствию данных в профиле)"),
        ("74", "Kirwan B., Ainsworth L. K. (Eds.) A Guide to Task Analysis. – "
               "London: Taylor & Francis, 1992. – 416 p."),
        ("75", "DeGrandis D. Making Work Visible: Exposing Time Theft to Optimize Work & Flow. – "
               "Portland: IT Revolution Press, 2017. – 256 p."),
        ("76", "Kaner C., Bach J., Pettichord B. Lessons Learned in Software Testing. – "
               "New York: Wiley, 2002. – 288 p."),
        ("77", "ISO/IEC 25010:2011. Systems and software engineering — Systems and software Quality "
               "Requirements and Evaluation (SQuaRE). – Geneva: ISO, 2011."),
    ]

    for num, text in refs:
        rp = bp(doc, fi=False, sb=1, sa=1)
        rp.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        ar(rp, f"[{num}] ", bold=True, sz=12)
        ar(rp, text, sz=12)


# ─── Запуск ─────────────────────────────────────────────────────────────────

def main():
    doc = Document(DOCX_PATH)
    build_section_3_8(doc)
    doc.save(DOCX_PATH)
    n_par = len(doc.paragraphs)
    n_tbl = len(doc.tables)
    print(f"Готово. Параграфов: {n_par}, таблиц: {n_tbl}")
    print(f"Файл: {DOCX_PATH}")


if __name__ == "__main__":
    main()
