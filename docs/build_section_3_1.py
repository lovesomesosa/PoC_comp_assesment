# -*- coding: utf-8 -*-
"""
Генерация раздела 3.1 ВКР по ГОСТ 7.32-2017.
Times New Roman 14pt, межстрочный 1.5, отступ 1.25 см, по ширине.
"""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import copy

# ─── Вспомогательные функции ────────────────────────────────────────────────

def set_page_margins(doc):
    section = doc.sections[0]
    section.left_margin   = Cm(3.0)
    section.right_margin  = Cm(1.5)
    section.top_margin    = Cm(2.0)
    section.bottom_margin = Cm(2.0)


def base_paragraph(doc, text="", bold=False, italic=False,
                   align=WD_ALIGN_PARAGRAPH.JUSTIFY, first_indent=True,
                   space_before=0, space_after=0):
    p = doc.add_paragraph()
    p.alignment = align
    fmt = p.paragraph_format
    fmt.line_spacing = Pt(21)          # 1.5 × 14pt
    fmt.space_before  = Pt(space_before)
    fmt.space_after   = Pt(space_after)
    if first_indent:
        fmt.first_line_indent = Cm(1.25)
    else:
        fmt.first_line_indent = Cm(0)

    if text:
        run = p.add_run(text)
        run.font.name = "Times New Roman"
        run.font.size = Pt(14)
        run.bold   = bold
        run.italic = italic
        # Кириллица через rPr/rFonts
        rpr = run._r.get_or_add_rPr()
        rfonts = OxmlElement("w:rFonts")
        rfonts.set(qn("w:ascii"),      "Times New Roman")
        rfonts.set(qn("w:hAnsi"),      "Times New Roman")
        rfonts.set(qn("w:cs"),         "Times New Roman")
        rfonts.set(qn("w:eastAsia"),   "Times New Roman")
        rpr.insert(0, rfonts)
    return p


def add_run(para, text, bold=False, italic=False):
    run = para.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(14)
    run.bold   = bold
    run.italic = italic
    rpr = run._r.get_or_add_rPr()
    rfonts = OxmlElement("w:rFonts")
    rfonts.set(qn("w:ascii"),    "Times New Roman")
    rfonts.set(qn("w:hAnsi"),    "Times New Roman")
    rfonts.set(qn("w:cs"),       "Times New Roman")
    rfonts.set(qn("w:eastAsia"), "Times New Roman")
    rpr.insert(0, rfonts)
    return run


def heading(doc, text, level=2):
    """Заголовок подраздела без отступа, жирный, по левому краю."""
    p = base_paragraph(doc, text, bold=True,
                       align=WD_ALIGN_PARAGRAPH.LEFT,
                       first_indent=False,
                       space_before=6, space_after=3)
    return p


def para(doc, text, first_indent=True):
    """Обычный абзац с отступом."""
    return base_paragraph(doc, text, first_indent=first_indent)


def add_footnote_ref(para, number):
    """Добавляет верхний индекс [N] как ссылку на источник."""
    run = para.add_run(f" [{number}]")
    run.font.name = "Times New Roman"
    run.font.size = Pt(14)
    run.font.superscript = True


def add_table(doc, headers, rows, caption=None, caption_num=None):
    """Таблица ГОСТ: заголовок над таблицей, шрифт 12pt внутри."""
    if caption:
        cp = base_paragraph(doc, f"Таблица {caption_num} – {caption}",
                            align=WD_ALIGN_PARAGRAPH.LEFT,
                            first_indent=False, space_before=6, space_after=3)
        for run in cp.runs:
            run.font.size = Pt(12)

    col_count = len(headers)
    table = doc.add_table(rows=1 + len(rows), cols=col_count)
    table.style = "Table Grid"

    # Заголовок таблицы
    hdr_cells = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr_cells[i].text = h
        hdr_cells[i].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        for para_t in hdr_cells[i].paragraphs:
            para_t.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in para_t.runs:
                run.bold = True
                run.font.name = "Times New Roman"
                run.font.size = Pt(12)
        # Серый фон заголовка
        tc = hdr_cells[i]._tc
        tcPr = tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), "D9D9D9")
        tcPr.append(shd)

    # Строки данных
    for r_idx, row_data in enumerate(rows):
        cells = table.rows[r_idx + 1].cells
        for c_idx, cell_text in enumerate(row_data):
            cells[c_idx].text = cell_text
            cells[c_idx].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            for para_t in cells[c_idx].paragraphs:
                para_t.alignment = WD_ALIGN_PARAGRAPH.LEFT
                for run in para_t.runs:
                    run.font.name = "Times New Roman"
                    run.font.size = Pt(12)

    # После таблицы — пустой абзац
    base_paragraph(doc, "", first_indent=False, space_before=3, space_after=3)
    return table


def page_break(doc):
    doc.add_page_break()


# ─── Основной контент ────────────────────────────────────────────────────────

def build_section_3_1(doc):

    # ── Заголовок главы ──────────────────────────────────────────────────────
    p = base_paragraph(doc,
        "3 ПРОЕКТИРОВАНИЕ СИСТЕМЫ ОЦЕНКИ КОМПЕТЕНЦИЙ",
        bold=True,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        first_indent=False,
        space_before=0, space_after=6)

    # ── 3.1 ──────────────────────────────────────────────────────────────────
    heading(doc, "3.1 Методологическое основание модели компетенций")

    # ── 3.1.1 ────────────────────────────────────────────────────────────────
    heading(doc, "3.1.1 Понятие компетенции в контексте оценки ИТ-специалистов")

    p = para(doc,
        "Понятие «компетенция» в профессиональном контексте было введено Д. МакКлелландом "
        "в 1973 году как альтернатива традиционным интеллектуальным тестам: компетенция "
        "определялась как наблюдаемая характеристика личности, предсказывающая "
        "эффективность выполнения работы в реальных условиях [1]. Впоследствии "
        "Л. Спенсер и С. Спенсер систематизировали это понятие, разграничив "
        "«пороговые» компетенции — необходимый минимум для выполнения функции — "
        "и «дифференцирующие» — те, что отличают высокоэффективных специалистов [2].")

    p = para(doc,
        "В сфере разработки программного обеспечения компетенции обладают рядом "
        "особенностей, отличающих их от компетенций в других профессиональных областях. "
        "Во-первых, значительная часть профессиональной деятельности разработчика "
        "фиксируется в цифровых артефактах: репозиториях кода, системах управления "
        "задачами, журналах сборки и отчётах о тестировании. Это создаёт возможность "
        "для объективной, частично автоматизированной оценки без привлечения "
        "экспертных наблюдателей. Во-вторых, техническая часть стека знаний обновляется "
        "со средним периодом в 3–5 лет [3], что требует от модели компетенций "
        "иерархической структуры с разделением на «вечные» инженерные принципы "
        "и конкретные технологические инструменты.")

    p = para(doc,
        "В настоящей работе компетенция определяется как наблюдаемая и измеримая "
        "способность специалиста применять совокупность знаний, умений и поведенческих "
        "паттернов для решения профессиональных задач на заданном уровне качества. "
        "Каждая компетенция операционализирована через набор индикаторов — конкретных, "
        "верифицируемых по артефактам признаков её проявления.")

    # ── 3.1.2 ────────────────────────────────────────────────────────────────
    heading(doc, "3.1.2 Обзор существующих фреймворков компетенций")

    p = para(doc,
        "Перед проектированием собственной модели был проведён анализ наиболее "
        "распространённых фреймворков компетенций в области информационных технологий. "
        "В качестве кандидатов рассматривались четыре системы: SFIA версии 9, "
        "европейская рамка DigComp 2.2, американская база профессий O*NET "
        "и корпоративные грейдовые матрицы. Краткая характеристика каждого "
        "фреймворка приведена ниже.")

    p = para(doc,
        "SFIA (Skills Framework for the Information Age) — международный отраслевой "
        "стандарт, разработанный SFIA Foundation совместно с ведущими ИТ-организациями "
        "Великобритании. Девятая версия, выпущенная в 2021 году, описывает "
        "более 120 профессиональных навыков и 6 поведенческих факторов, "
        "распределённых по 7 уровням сложности — от уровня 1 «Follow» до "
        "уровня 7 «Set Strategy». Каждый уровень характеризуется дескрипторами "
        "автономии, влияния, сложности и бизнес-навыков [4].")

    p = para(doc,
        "DigComp (Digital Competence Framework for Citizens) — рамочная модель "
        "Европейской комиссии, ориентированная прежде всего на цифровую грамотность "
        "граждан, а не профессиональных ИТ-специалистов. Версия 2.2, опубликованная "
        "в 2022 году, охватывает пять компетентностных областей и 21 компетенцию "
        "на восьми уровнях владения. Модель недостаточно детализирована применительно "
        "к разработке программного обеспечения и не разграничивает "
        "инженерные практики и технические навыки [5].")

    p = para(doc,
        "O*NET (Occupational Information Network) — база данных Министерства труда "
        "США, содержащая структурированные описания профессий, включая перечни "
        "навыков, знаний и рабочих активностей. Для профессии «Software Developer» "
        "O*NET предоставляет развёрнутые списки компетенций, однако модель "
        "ориентирована на статическое описание профессии, а не на динамическую "
        "оценку уровня владения. Кроме того, данные модели адаптированы "
        "к американскому рынку труда и требуют существенной локализации [6].")

    p = para(doc,
        "Корпоративные грейдовые матрицы — внутренние документы технологических "
        "компаний (Яндекс, Google, Spotify и др.), описывающие ожидания по грейдам. "
        "Преимущество таких матриц — высокая специфичность под конкретную "
        "организационную культуру; недостаток — закрытость, несистематичность "
        "и отсутствие единого языка описания уровней.")

    # Таблица сравнения
    headers = ["Критерий", "SFIA v9", "DigComp 2.2", "O*NET", "Корп. матрицы"]
    rows = [
        ["Охват ИТ-профессий",
         "Полный (120+ навыков)",
         "Частичный (гражданская грамотность)",
         "Полный (статические описания)",
         "Точечный (одна компания)"],
        ["Детализация уровней",
         "7 уровней с дескрипторами",
         "8 уровней",
         "Нет явных уровней",
         "3–6 грейдов"],
        ["Поведенческие факторы",
         "Да (6 Behavioural Factors)",
         "Частично",
         "Нет",
         "Редко"],
        ["Открытость стандарта",
         "Открытый (Creative Commons)",
         "Открытый (EU)",
         "Открытый (Gov. US)",
         "Закрытый"],
        ["Применимость к оценке",
         "Высокая",
         "Низкая",
         "Средняя",
         "Средняя"],
        ["Привязка к артефактам",
         "Возможна",
         "Не предусмотрена",
         "Не предусмотрена",
         "Частично"],
        ["Международное признание",
         "Да (ISO/IEC 17024)",
         "Да (EU)",
         "Да (USA)",
         "Нет"],
    ]
    add_table(doc, headers, rows,
              caption="Сравнительный анализ фреймворков компетенций ИТ-специалистов",
              caption_num=3.1)

    p = para(doc,
        "Анализ показывает, что SFIA v9 обладает наилучшим сочетанием "
        "профессиональной специфичности, детализации уровней, наличия поведенческих "
        "факторов и открытости стандарта, что делает его основным методологическим "
        "источником для настоящей работы.")

    # ── 3.1.3 ────────────────────────────────────────────────────────────────
    heading(doc, "3.1.3 Обоснование выбора SFIA v9 и адаптация к предметной области")

    p = para(doc,
        "Фреймворк SFIA v9 выбран в качестве методологической основы по следующим "
        "обоснованиям. Первое — наличие многоуровневой шкалы с семью дескрипторными "
        "уровнями, охватывающей весь диапазон от начинающего специалиста до "
        "стратегического лидера. Это позволяет однозначно соотнести "
        "корпоративные грейды с международными уровнями зрелости. Второе — "
        "выделение в отдельный раздел «Behavioural Factors» (поведенческих факторов), "
        "описывающих командную и коммуникационную составляющую профессиональной "
        "деятельности; именно эти факторы труднее всего поддаются формализации "
        "и чаще всего игнорируются в технических грейдовых матрицах [4]. "
        "Третье — открытая лицензия Creative Commons Attribution 4.0, "
        "допускающая некоммерческое использование и адаптацию дескрипторов.")

    p = para(doc,
        "Вместе с тем SFIA v9 не является единственным источником модели. "
        "Для технических (hard) компетенций дескрипторы формировались "
        "на основе отраслевых стандартов и спецификаций: архитектурные "
        "ограничения REST определены в диссертации Р. Филдинга [7], "
        "спецификация OCI Image Manifest — консорциумом Cloud Native Computing "
        "Foundation [8], стандарты написания кода на Python закреплены "
        "в PEP 8 и PEP 20 [9]. Для процессных (process) компетенций "
        "применялись Conventional Commits Specification v1.0 [10], "
        "модель GitFlow (В. Дриссен, 2010) [11] и рекомендации "
        "Google Engineering Practices [12].")

    p = para(doc,
        "Таким образом, в настоящей работе принята гибридная методологическая "
        "основа: SFIA v9 Behavioural Factors — для блока мягких компетенций, "
        "международные технические стандарты — для блока технических компетенций, "
        "инженерные спецификации — для блока процессных компетенций.")

    # ── 3.1.4 ────────────────────────────────────────────────────────────────
    heading(doc, "3.1.4 Принципы построения модели компетенций")

    p = para(doc,
        "При проектировании модели были сформулированы четыре ключевых принципа, "
        "определяющих её архитектуру и отличающих её от типичных грейдовых матриц.")

    # Принцип 1
    p = base_paragraph(doc, first_indent=False,
                       align=WD_ALIGN_PARAGRAPH.JUSTIFY)
    add_run(p, "Принцип 1. Операционализация через наблюдаемые индикаторы.", bold=True)
    add_run(p,
        " Каждая компетенция выражается не через абстрактное описание ("
        "«умеет работать с базами данных»), а через набор конкретных, "
        "проверяемых индикаторов с явным источником данных, оператором "
        "и пороговым значением. Этот принцип восходит к работам Блума, "
        "постулирующим необходимость операционального определения учебных целей [13], "
        "и в контексте оценки персонала обеспечивает воспроизводимость "
        "и устранение субъективности.")
    p.paragraph_format.line_spacing = Pt(21)
    p.paragraph_format.first_line_indent = Cm(1.25)

    p = base_paragraph(doc, first_indent=False,
                       align=WD_ALIGN_PARAGRAPH.JUSTIFY)
    add_run(p, "Принцип 2. Кумулятивность уровней.", bold=True)
    add_run(p,
        " Каждый последующий уровень владения компетенцией включает "
        "все требования предыдущего. Оценка производится относительно "
        "ожидаемого уровня для конкретного грейда, что позволяет "
        "фиксировать как недостижение ожиданий, так и их превышение. "
        "Данный принцип соответствует иерархической модели приобретения "
        "навыков Дрейфуса и Дрейфуса [14], где переход с уровня "
        "«новичок» к уровню «эксперт» описывается как качественный "
        "сдвиг в способе работы с проблемой.")
    p.paragraph_format.line_spacing = Pt(21)
    p.paragraph_format.first_line_indent = Cm(1.25)

    p = base_paragraph(doc, first_indent=False,
                       align=WD_ALIGN_PARAGRAPH.JUSTIFY)
    add_run(p, "Принцип 3. Привязка к артефактам.", bold=True)
    add_run(p,
        " Каждый индикатор привязан к конкретному источнику данных — "
        "цифровому артефакту, объективно существующему в рабочей среде: "
        "истории коммитов, описанию pull request, журналу задач, "
        "конфигурации CI/CD или записи HR-интервью. Это исключает "
        "необходимость специальных тестирований и обеспечивает оценку "
        "на основе реальной производственной деятельности.")
    p.paragraph_format.line_spacing = Pt(21)
    p.paragraph_format.first_line_indent = Cm(1.25)

    p = base_paragraph(doc, first_indent=False,
                       align=WD_ALIGN_PARAGRAPH.JUSTIFY)
    add_run(p, "Принцип 4. Мультиисточниковость.", bold=True)
    add_run(p,
        " Оценка одного индикатора опирается на один, строго "
        "определённый источник данных; совокупность индикаторов "
        "компетенции охватывает несколько независимых источников. "
        "Такой подход реализует принцип триангуляции данных, "
        "снижающий систематическую ошибку, возникающую при "
        "использовании единственного источника (halo effect, "
        "confirmation bias) [15].")
    p.paragraph_format.line_spacing = Pt(21)
    p.paragraph_format.first_line_indent = Cm(1.25)

    # ── 3.1.5 ────────────────────────────────────────────────────────────────
    heading(doc, "3.1.5 Соответствие грейдов уровням SFIA v9")

    p = para(doc,
        "В разрабатываемой системе используется четырёхуровневая шкала "
        "корпоративных грейдов: Junior, Middle, Senior, Lead. "
        "Грейд отражает совокупный уровень профессиональной зрелости "
        "специалиста и определяет, какой уровень владения каждой "
        "компетенцией считается ожидаемым при оценке. "
        "Таблица 3.2 устанавливает соответствие между грейдами "
        "и уровнями SFIA v9, а также характеризует ожидаемый "
        "профессиональный профиль на каждом грейде.")

    headers2 = ["Грейд", "SFIA-\nуровень", "Название уровня SFIA",
                "Характеристика профессиональной зрелости"]
    rows2 = [
        ["Junior", "L2", "Assisted",
         "Выполняет задачи под руководством, следует установленным "
         "процедурам, открыт к обратной связи. Принимает решения "
         "в рамках чётко определённых задач."],
        ["Middle", "L3–L4", "Applied / Enabled",
         "Самостоятельно решает типовые задачи, начинает влиять "
         "на технические решения команды. Адаптирует известные "
         "подходы к новым контекстам."],
        ["Senior", "L5", "Ensured",
         "Отвечает за техническую зрелость команды и надёжность "
         "системы. Принимает архитектурные решения, формирует "
         "стандарты работы, развивает младших коллег."],
        ["Lead", "L6", "Initiated",
         "Формирует культуру и направление развития инженерного "
         "подразделения. Принимает стратегические решения, "
         "выстраивает партнёрства, влияет на профессиональное сообщество."],
    ]
    add_table(doc, headers2, rows2,
              caption="Соответствие корпоративных грейдов уровням SFIA v9",
              caption_num=3.2)

    p = para(doc,
        "Установленное соответствие используется при проектировании "
        "параметра expected_min_level — атрибута каждой компетенции, "
        "задающего минимально ожидаемый уровень владения для каждого "
        "грейда. Это решение позволяет применять единый эталонный "
        "профиль при оценке специалистов любого грейда, "
        "варьируя лишь точку отсчёта.")

    # ── Список источников ────────────────────────────────────────────────────
    heading(doc, "Список источников к разделу 3.1")

    refs = [
        "McClelland D.C. Testing for competence rather than for "
        "«intelligence» // American Psychologist. – 1973. – Vol. 28, No. 1. – P. 1–14.",

        "Spencer L.M., Spencer S.M. Competence at Work: Models for Superior Performance. "
        "– New York: John Wiley & Sons, 1993. – 384 p.",

        "StackOverflow Developer Survey 2023 [Электронный ресурс]. – "
        "URL: https://survey.stackoverflow.co/2023/ (дата обращения: 15.04.2025).",

        "SFIA Foundation. Skills Framework for the Information Age. "
        "Version 9. – London: SFIA Foundation, 2021. – 198 p. "
        "[Электронный ресурс]. – URL: https://sfia-online.org.",

        "Vuorikari R., Kluzer S., Punie Y. DigComp 2.2: The Digital Competence "
        "Framework for Citizens. – Luxembourg: Publications Office of the EU, 2022. – 98 p.",

        "O*NET Content Model Reference. Software Developers, Applications. "
        "– Washington D.C.: U.S. Department of Labor, 2023 "
        "[Электронный ресурс]. – URL: https://www.onetonline.org.",

        "Fielding R.T. Architectural Styles and the Design of Network-Based "
        "Software Architectures: Ph.D. Dissertation. – Irvine: University of "
        "California, 2000. – 180 p.",

        "Open Container Initiative. OCI Image Manifest Specification v1.1.0 "
        "[Электронный ресурс]. – URL: https://opencontainers.org (дата обращения: 20.03.2025).",

        "van Rossum G., Warsaw B., Coghlan A. PEP 8 – Style Guide for Python Code "
        "[Электронный ресурс]. – URL: https://peps.python.org/pep-0008/ "
        "(дата обращения: 10.02.2025).",

        "Conventional Commits. A specification for adding human and machine readable "
        "meaning to commit messages. Version 1.0.0 [Электронный ресурс]. – "
        "URL: https://www.conventionalcommits.org (дата обращения: 10.02.2025).",

        "Driessen V. A Successful Git Branching Model [Электронный ресурс]. – "
        "URL: https://nvie.com/posts/a-successful-git-branching-model/ "
        "(дата обращения: 12.02.2025). – 2010.",

        "Google Engineering Practices Documentation [Электронный ресурс]. – "
        "URL: https://google.github.io/eng-practices/ (дата обращения: 15.02.2025).",

        "Bloom B.S. et al. Taxonomy of Educational Objectives: "
        "The Classification of Educational Goals. Handbook I: Cognitive Domain. "
        "– New York: McKay, 1956. – 207 p.",

        "Dreyfus H.L., Dreyfus S.E. Mind over Machine: The Power of Human "
        "Intuition and Expertise in the Era of the Computer. "
        "– New York: Free Press, 1986. – 231 p.",

        "Denzin N.K. The Research Act: A Theoretical Introduction to "
        "Sociological Methods. – New York: McGraw-Hill, 1978. – 370 p.",
    ]
    for i, ref in enumerate(refs, 1):
        rp = base_paragraph(doc, f"{i}. {ref}", first_indent=False,
                            align=WD_ALIGN_PARAGRAPH.JUSTIFY)
        for run in rp.runs:
            run.font.size = Pt(12)
        rp.paragraph_format.line_spacing = Pt(18)
        rp.paragraph_format.space_after  = Pt(0)


# ─── Запуск ─────────────────────────────────────────────────────────────────

def main():
    doc = Document()
    set_page_margins(doc)

    # Убираем стандартный отступ Normal-стиля
    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(14)
    style.paragraph_format.line_spacing  = Pt(21)
    style.paragraph_format.space_before  = Pt(0)
    style.paragraph_format.space_after   = Pt(0)

    build_section_3_1(doc)

    out = (
        r"e:\PNRPU\4year\diplom\project\assessment\profiles\prototype_ v1"
        r"\docs\ВКР_Раздел_3.docx"
    )
    doc.save(out)
    print(f"Сохранено: {out}")


if __name__ == "__main__":
    main()
