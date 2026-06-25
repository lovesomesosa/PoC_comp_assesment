# -*- coding: utf-8 -*-
"""
Добавляет раздел 3.2 в существующий ВКР_Раздел_3.docx (ГОСТ 7.32-2017).
"""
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

# ─── Вспомогательные функции (дублируем из 3.1) ─────────────────────────────

def _set_run_font(run):
    rpr = run._r.get_or_add_rPr()
    rfonts = OxmlElement("w:rFonts")
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attr), "Times New Roman")
    rpr.insert(0, rfonts)


def base_paragraph(doc, text="", bold=False, italic=False,
                   align=WD_ALIGN_PARAGRAPH.JUSTIFY,
                   first_indent=True, space_before=0, space_after=0,
                   font_size=14):
    p = doc.add_paragraph()
    p.alignment = align
    fmt = p.paragraph_format
    fmt.line_spacing    = Pt(21)
    fmt.space_before    = Pt(space_before)
    fmt.space_after     = Pt(space_after)
    fmt.first_line_indent = Cm(1.25) if first_indent else Cm(0)
    if text:
        run = p.add_run(text)
        run.font.name = "Times New Roman"
        run.font.size = Pt(font_size)
        run.bold = bold
        run.italic = italic
        _set_run_font(run)
    return p


def add_run(para, text, bold=False, italic=False, size=14):
    run = para.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    _set_run_font(run)
    return run


def heading(doc, text, space_before=8):
    return base_paragraph(doc, text, bold=True,
                          align=WD_ALIGN_PARAGRAPH.LEFT,
                          first_indent=False,
                          space_before=space_before, space_after=3)


def para(doc, text, first_indent=True, size=14):
    return base_paragraph(doc, text, first_indent=first_indent,
                          font_size=size)


def add_table(doc, headers, rows, caption, caption_num,
              col_widths=None, font_size=11):
    cp = base_paragraph(doc,
                        f"Таблица {caption_num} – {caption}",
                        align=WD_ALIGN_PARAGRAPH.LEFT,
                        first_indent=False, space_before=6, space_after=2)
    for run in cp.runs:
        run.font.size = Pt(12)

    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"

    if col_widths:
        for i, w in enumerate(col_widths):
            for row in table.rows:
                row.cells[i].width = Cm(w)

    # Заголовок
    hdr = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = h
        hdr[i].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        for pp in hdr[i].paragraphs:
            pp.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in pp.runs:
                run.bold = True
                run.font.name = "Times New Roman"
                run.font.size = Pt(font_size)
        tcPr = hdr[i]._tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), "D9D9D9")
        tcPr.append(shd)

    # Строки
    for r_i, row_data in enumerate(rows):
        cells = table.rows[r_i + 1].cells
        for c_i, cell_text in enumerate(row_data):
            cells[c_i].text = cell_text
            cells[c_i].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            for pp in cells[c_i].paragraphs:
                pp.alignment = WD_ALIGN_PARAGRAPH.LEFT
                pp.paragraph_format.space_before = Pt(1)
                pp.paragraph_format.space_after  = Pt(1)
                for run in pp.runs:
                    run.font.name = "Times New Roman"
                    run.font.size = Pt(font_size)

    base_paragraph(doc, "", first_indent=False, space_before=3, space_after=3)
    return table


def add_code_block(doc, lines):
    """Блок кода: Courier New 11pt, без отступа."""
    for line in lines:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.line_spacing = Pt(14)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after  = Pt(0)
        p.paragraph_format.first_line_indent = Cm(0)
        run = p.add_run(line)
        run.font.name = "Courier New"
        run.font.size = Pt(10)


# ─── Раздел 3.2 ─────────────────────────────────────────────────────────────

def build_section_3_2(doc):

    doc.add_page_break()
    heading(doc, "3.2 Концептуальная структура модели компетенций", space_before=0)

    # ── 3.2.1 ────────────────────────────────────────────────────────────────
    heading(doc, "3.2.1 Трёхблочная архитектура компетентностной модели")

    para(doc,
        "Разработанная модель компетенций охватывает три принципиально "
        "различные категории профессиональных характеристик специалиста, "
        "что обусловлено природой деятельности разработчика программного "
        "обеспечения. Первая категория — технические знания и навыки, "
        "непосредственно связанные с применением конкретных технологий, "
        "языков программирования и инструментов (далее — Hard Skills). "
        "Вторая категория — инженерные практики и рабочие процессы, "
        "определяющие качество взаимодействия специалиста с командой "
        "через цифровые артефакты (далее — Process Skills). "
        "Третья категория — поведенческие и коммуникационные компетенции, "
        "проявляющиеся в межличностном взаимодействии (далее — Soft Skills).")

    para(doc,
        "Необходимость трёхблочного разделения обусловлена следующими "
        "соображениями. Технические и процессные компетенции принципиально "
        "различаются по методу оценки: первые проверяются по статическим "
        "артефактам кода и конфигураций, вторые — по динамике рабочих "
        "процессов (история коммитов, жизненный цикл pull request, "
        "поведение в трекере задач). Мягкие компетенции не имеют "
        "однозначно верифицируемых цифровых артефактов и оцениваются "
        "через структурированное HR-интервью с дополнительной "
        "качественной проверкой посредством языковых моделей. "
        "Таким образом, разделение на блоки определяет не только "
        "тематику компетенций, но и методологию их измерения.")

    para(doc,
        "Итоговая модель включает 29 компетенций и 531 индикатор, "
        "распределённых следующим образом: блок Hard Skills — "
        "15 компетенций; блок Process Skills — 8 компетенций; "
        "блок Soft Skills — 6 компетенций.")

    # ── 3.2.2 — Таблица всех 29 компетенций ──────────────────────────────────
    heading(doc, "3.2.2 Перечень компетенций модели")

    para(doc,
        "Полный перечень компетенций, включённых в модель, приведён "
        "в таблице 3.3. Для каждой компетенции указаны: "
        "уникальный идентификатор (ID), наименование, блок, "
        "количество уровней владения, суммарное количество "
        "индикаторов по всем уровням, а также ожидаемый уровень "
        "владения для каждого из четырёх грейдов.")

    headers = ["ID компетенции", "Наименование", "Блок",
               "Ур.", "Инд.",
               "J", "M", "Sr", "L"]

    HARD = [
        ("hard_python",             "Python",                                       "Hard", "5","19","2","3","4","4"),
        ("hard_sql_databases",      "SQL и реляционные БД (PostgreSQL/MySQL)",       "Hard", "5","16","2","3","4","4"),
        ("hard_docker",             "Docker",                                        "Hard", "5","15","2","3","4","4"),
        ("hard_rest_api_design",    "REST API Design",                               "Hard", "5","17","2","3","4","4"),
        ("hard_message_brokers",    "Message Brokers (Kafka / RabbitMQ)",            "Hard", "5","15","2","3","4","4"),
        ("hard_redis_caching",      "Redis / Кэширование",                           "Hard", "5","15","2","3","4","4"),
        ("hard_git",                "Git",                                           "Hard", "5","16","2","3","4","4"),
        ("hard_ci_cd",              "CI/CD",                                         "Hard", "5","15","2","3","4","4"),
        ("hard_linux_admin",        "Linux",                                         "Hard", "5","14","2","3","4","4"),
        ("hard_kubernetes",         "Kubernetes",                                    "Hard", "5","16","2","3","4","4"),
        ("hard_oop_patterns",       "ООП и паттерны проектирования (SOLID, GoF)",    "Hard", "5","16","2","3","4","4"),
        ("hard_testing",            "Тестирование (Unit, Integration, E2E)",         "Hard", "5","18","2","3","4","4"),
        ("hard_microservices",      "Микросервисная архитектура",                    "Hard", "5","15","2","3","4","4"),
        ("hard_code_review_comms",  "Code Review и культура обратной связи",         "Hard", "5","16","2","3","4","4"),
        ("hard_monitoring",         "Мониторинг и Observability (Grafana, Prometheus, Logging)", "Hard", "5","16","2","3","4","4"),
    ]
    PROCESS = [
        ("proc_git_branching",               "Git Flow / стратегии ветвления",                  "Process","4","21","2","3","4","4"),
        ("proc_commit_quality",              "Качество коммитов",                               "Process","4","22","2","3","4","4"),
        ("proc_pull_request_authoring",      "Работа с Pull Request (как автор)",               "Process","4","25","2","3","4","4"),
        ("proc_code_review_as_author",       "Code Review: реакция автора на замечания",        "Process","4","18","2","3","4","4"),
        ("proc_code_review_as_reviewer",     "Code Review: инициатива ревьюера",               "Process","4","21","2","3","4","4"),
        ("proc_bpm_status_hygiene",          "Актуализация состояния задачи в BPM",             "Process","4","18","2","3","4","4"),
        ("proc_deadline_adherence",          "Соблюдение дедлайнов",                            "Process","4","18","2","3","4","4"),
        ("proc_bpm_task_description_quality","Описание постановки задачи в BPM",               "Process","4","21","2","3","4","4"),
    ]
    SOFT = [
        ("soft_collaboration",   "Collaboration and Partnership",          "Soft","4","22","1","2","3","4"),
        ("soft_communication",   "Communication",                          "Soft","4","22","1","2","3","4"),
        ("soft_decision_making", "Decision Making",                        "Soft","4","22","1","2","3","4"),
        ("soft_learning",        "Learning and Professional Development",  "Soft","4","22","1","2","3","4"),
        ("soft_creativity",      "Creativity and Innovation",              "Soft","4","19","1","2","3","4"),
        ("soft_leadership",      "Leadership and Management",              "Soft","4","21","1","2","3","4"),
    ]

    rows = [list(r) for r in HARD + PROCESS + SOFT]
    add_table(doc, headers, rows,
              caption="Перечень компетенций эталонной модели (J — Junior, M — Middle, Sr — Senior, L — Lead)",
              caption_num="3.3",
              col_widths=[3.8, 5.6, 1.6, 0.7, 0.7, 0.5, 0.5, 0.5, 0.5],
              font_size=10)

    para(doc,
        "Столбцы «J», «M», «Sr», «L» содержат ожидаемый уровень "
        "владения компетенцией (от 1 до 4) для соответствующего грейда. "
        "Следует отметить, что для блоков Hard и Process ожидаемый "
        "уровень на грейдах Senior и Lead совпадает и равен 4, "
        "поскольку четвёртый уровень определяет архитектурно-лидерскую "
        "зрелость. Для блока Soft разброс уровней больше: "
        "Junior ожидается на уровне 1, Lead — на уровне 4, "
        "что отражает принципиальное различие в зоне влияния "
        "и управленческой ответственности.")

    # ── 3.2.3 — Иерархия ──────────────────────────────────────────────────────
    heading(doc, "3.2.3 Иерархическая организация модели")

    para(doc,
        "Модель компетенций имеет четырёхуровневую иерархию. "
        "На верхнем уровне находится блок компетенций, объединяющий "
        "смежные по природе компетенции. Второй уровень — отдельная "
        "компетенция с уникальным идентификатором и набором атрибутов. "
        "Третий уровень — уровень владения компетенцией, "
        "соответствующий одному из четырёх грейдов. "
        "Четвёртый, нижний уровень — индикатор: наименьшая атомарная "
        "единица модели, описывающая конкретное наблюдаемое "
        "поведение или измеримый параметр.")

    # ASCII-схема иерархии
    para(doc, "Структурная схема иерархии модели представлена ниже.", first_indent=True)
    base_paragraph(doc, "", first_indent=False)

    scheme_lines = [
        "  Модель компетенций",
        "  │",
        "  ├── Блок Hard Skills (15 компетенций)",
        "  │   └── Компетенция: hard_python «Python»",
        "  │       ├── Уровень 1 (Junior)  → 4 индикатора",
        "  │       ├── Уровень 2 (Middle)  → 4 индикатора",
        "  │       ├── Уровень 3 (Senior)  → 5 индикаторов",
        "  │       └── Уровень 4 (Lead)    → 6 индикаторов",
        "  │           └── Индикатор: py_type_hints_ratio",
        "  │               operator: >=   threshold: 80   data_source: git_ast",
        "  │",
        "  ├── Блок Process Skills (8 компетенций)",
        "  │   └── Компетенция: proc_commit_quality «Качество коммитов»",
        "  │       ├── Уровень 1 → 5 индикаторов",
        "  │       └── ...",
        "  │",
        "  └── Блок Soft Skills (6 компетенций, SFIA v9)",
        "      └── Компетенция: soft_communication «Communication»",
        "          ├── Уровень 1 (Junior / SFIA L2)  → 5 индикаторов",
        "          ├── Уровень 2 (Middle / SFIA L3-4) → 6 индикаторов",
        "          ├── Уровень 3 (Senior / SFIA L5)  → 6 индикаторов",
        "          └── Уровень 4 (Lead / SFIA L6)    → 5 индикаторов",
    ]
    add_code_block(doc, scheme_lines)
    base_paragraph(doc, "", first_indent=False, space_before=2)

    para(doc,
        "Данная иерархия обеспечивает масштабируемость модели: "
        "добавление новой компетенции не требует изменений "
        "в алгоритме оценки, поскольку все компетенции обрабатываются "
        "единообразно. Добавление нового грейда сводится к расширению "
        "словаря expected_min_level в описании каждой компетенции. "
        "Изменение пороговых значений индикаторов производится "
        "исключительно в конфигурационном файле эталона "
        "без модификации программного кода.")

    # ── 3.2.4 — Схема индикатора ──────────────────────────────────────────────
    heading(doc, "3.2.4 Схема индикатора компетенции")

    para(doc,
        "Индикатор является базовой единицей измерения в модели. "
        "Каждый индикатор описывается набором атрибутов, "
        "составляющих его формальную схему. Ниже приведён "
        "полный перечень атрибутов с пояснением назначения каждого.")

    ind_headers = ["Атрибут", "Тип данных", "Назначение"]
    ind_rows = [
        ["indicator_id",  "string",          "Уникальный идентификатор индикатора в пределах всей модели. "
                                              "Используется для сопоставления фактического значения "
                                              "с эталонным."],
        ["description",   "string",          "Текстовое описание того, что измеряет индикатор. "
                                              "Для HR-индикаторов формулируется как вопрос; "
                                              "для автоматических — как утверждение."],
        ["data_source",   "string (enum)",   "Источник данных, из которого извлекается значение "
                                              "индикатора (git_files, git_ast, pr_comments, "
                                              "bpm_tasks, hr_interview, llm_analysis и др.)."],
        ["operator",      "string (enum)",   "Оператор сравнения: >=, <=, >, <, ==. "
                                              "Определяет направление оценки: "
                                              "превышение или достижение порога."],
        ["threshold",     "number | bool | string",
                                             "Пороговое значение. Тип зависит от data_source: "
                                              "число — для метрик; true/false — для булевых проверок; "
                                              "«yes» — для HR-ответов."],
        ["unit",          "string",          "Единица измерения фактического значения: "
                                              "«%», «count», «boolean», «string»."],
        ["critical",      "boolean",         "Признак критичности: индикатор, помеченный как critical, "
                                              "при невыполнении блокирует засчитывание уровня "
                                              "независимо от остальных индикаторов."],
        ["hr_probe",      "string (опц.)",   "Уточняющий вопрос для HR-интервьюера. "
                                              "Используется для верификации ответа кандидата "
                                              "и исключения социально желательных ответов. "
                                              "Присутствует только в HR-индикаторах."],
        ["llm_prompt",    "string (опц.)",   "Шаблон промпта для языковой модели. "
                                              "Содержит плейсхолдер {artifacts}, "
                                              "который заменяется текстом реальных артефактов "
                                              "в процессе оценки. Присутствует только "
                                              "в индикаторах с data_source = llm_analysis."],
        ["expected_answer","string (опц.)",  "Ожидаемый ответ для HR-индикатора («yes»). "
                                              "Используется при формировании отчёта "
                                              "для выделения невыполненных условий."],
    ]
    add_table(doc, ind_headers, ind_rows,
              caption="Схема атрибутов индикатора компетенции",
              caption_num="3.4",
              col_widths=[3.5, 3.0, 9.5],
              font_size=10)

    para(doc,
        "Для наглядности приведём два примера индикаторов "
        "с различными источниками данных и типами пороговых значений.")

    # Пример 1 — автоматический
    p = base_paragraph(doc, first_indent=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
    add_run(p, "Пример 1 — автоматический числовой индикатор", bold=True)
    add_run(p, " (компетенция hard_python, уровень 3):")
    p.paragraph_format.line_spacing = Pt(21)

    add_code_block(doc, [
        '  {',
        '    "indicator_id":  "py_type_hints_ratio",',
        '    "description":   "Доля функций с аннотациями типов >= 80%",',
        '    "data_source":   "git_ast",',
        '    "operator":      ">=",',
        '    "threshold":     80,',
        '    "unit":          "%",',
        '    "critical":      false',
        '  }',
    ])
    base_paragraph(doc, "", first_indent=False, space_before=2)

    # Пример 2 — HR
    p = base_paragraph(doc, first_indent=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
    add_run(p, "Пример 2 — HR-индикатор", bold=True)
    add_run(p, " (компетенция soft_communication, уровень 3 / Senior):")
    p.paragraph_format.line_spacing = Pt(21)

    add_code_block(doc, [
        '  {',
        '    "indicator_id":   "CM-S-1",',
        '    "description":    "Написал и внедрил в команде стандарт коммуникации',
        '                       (шаблон PR, RFC-процесс, структуру ADR),',
        '                       который команда использует без напоминаний?",',
        '    "data_source":    "hr_interview",',
        '    "operator":       "==",',
        '    "threshold":      "yes",',
        '    "unit":           "string",',
        '    "critical":       false,',
        '    "expected_answer":"yes",',
        '    "hr_probe":       "Покажите документ. Как внедряли? Что изменилось',
        '                       в качестве коммуникации команды после?"',
        '  }',
    ])
    base_paragraph(doc, "", first_indent=False, space_before=2)

    # Пример 3 — LLM
    p = base_paragraph(doc, first_indent=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
    add_run(p, "Пример 3 — LLM-индикатор", bold=True)
    add_run(p, " (компетенция soft_collaboration, уровень 1 / Junior):")
    p.paragraph_format.line_spacing = Pt(21)

    add_code_block(doc, [
        '  {',
        '    "indicator_id": "CP-J-llm",',
        '    "description":  "Письменная коммуникация соответствует уровню Junior',
        '                     (Collaboration and Partnership, SFIA L2)",',
        '    "data_source":  "llm_analysis",',
        '    "operator":     "==",',
        '    "threshold":    true,',
        '    "unit":         "boolean",',
        '    "llm_prompt":   "Ты — HR-специалист... Оцени {artifacts}...',
        '                     Верни JSON: {score, confidence, reasoning}"',
        '  }',
    ])
    base_paragraph(doc, "", first_indent=False, space_before=2)

    para(doc,
        "Три приведённых примера демонстрируют единство формального "
        "интерфейса индикатора при принципиальном различии источников "
        "данных. Алгоритм оценки работает с одной и той же структурой "
        "вне зависимости от типа индикатора, что обеспечивает "
        "расширяемость модели без изменения вычислительного ядра.")

    # ── 3.2.5 — Система expected_min_level ───────────────────────────────────
    heading(doc, "3.2.5 Система ожидаемых уровней владения")

    para(doc,
        "Ключевым механизмом, позволяющим применять единый эталонный "
        "профиль при оценке специалистов разных грейдов, является "
        "атрибут expected_min_level. Он задаётся для каждой компетенции "
        "отдельно и определяет, какой уровень владения считается "
        "ожидаемым для специалиста данного грейда. Алгоритм оценки "
        "использует этот атрибут для выбора эталонного уровня, "
        "относительно которого вычисляется балл компетенции.")

    para(doc,
        "Значения expected_min_level для каждого блока компетенций "
        "выбраны исходя из следующих соображений. Для Hard Skills "
        "уровень 2 (Middle) соответствует самостоятельному применению "
        "инструмента; уровень 3 (Senior) — способности проектировать "
        "решения и обучать других; уровень 4 (Lead) — принятию "
        "архитектурных решений уровня организации. Для Process Skills "
        "та же логика: уровень 2 — соблюдение регламента, "
        "уровень 3 — формирование регламента, уровень 4 — "
        "внедрение практик в масштабе нескольких команд. "
        "Для Soft Skills диапазон начинается с уровня 1 (Junior), "
        "поскольку даже базовые поведенческие компетенции "
        "требуют целенаправленного формирования.")

    eml_headers = ["Компетенция (группа)", "Junior", "Middle", "Senior", "Lead"]
    eml_rows = [
        ["Hard Skills (15 компетенций, пример: hard_python)", "2", "3", "4", "4"],
        ["Process Skills (8 компетенций, пример: proc_commit_quality)", "2", "3", "4", "4"],
        ["Soft Skills (6 компетенций, пример: soft_communication)", "1", "2", "3", "4"],
    ]
    add_table(doc, eml_headers, eml_rows,
              caption="Ожидаемые уровни владения (expected_min_level) по блокам компетенций",
              caption_num="3.5",
              col_widths=[7.0, 2.0, 2.0, 2.0, 2.0],
              font_size=11)

    para(doc,
        "Совпадение ожидаемых уровней Senior и Lead в блоках Hard "
        "и Process обоснованно: технические и процессные практики "
        "достигают потолка зрелости на уровне Senior. "
        "Дифференциация Lead от Senior происходит за счёт "
        "блока Soft Skills, где Lead ожидается на уровне 4 (SFIA L6), "
        "тогда как Senior — на уровне 3 (SFIA L5). "
        "Это отражает ключевое различие между ролями: "
        "Senior отвечает за техническую зрелость своей команды, "
        "Lead — за инженерную культуру и стратегическое направление "
        "всего подразделения.")

    # ── Выводы по 3.2 ────────────────────────────────────────────────────────
    heading(doc, "Выводы по разделу 3.2")

    para(doc,
        "В данном разделе спроектирована концептуальная структура "
        "модели компетенций бэкенд-разработчика. Модель содержит "
        "29 компетенций, организованных в три блока: "
        "Hard Skills (15), Process Skills (8) и Soft Skills (6). "
        "Общее число индикаторов составляет 531. "
        "Определена четырёхуровневая иерархия модели: "
        "блок — компетенция — уровень владения — индикатор. "
        "Формализована схема индикатора с десятью атрибутами, "
        "обеспечивающая единый интерфейс для трёх принципиально "
        "различных методов оценки: автоматического, "
        "LLM-анализа и HR-интервью. "
        "Введён механизм expected_min_level, позволяющий применять "
        "единый эталонный профиль при оценке специалистов "
        "всех четырёх грейдов.")


# ─── Запуск ─────────────────────────────────────────────────────────────────

def main():
    doc = Document(DOCX_PATH)
    build_section_3_2(doc)
    doc.save(DOCX_PATH)
    paras = [p.text for p in doc.paragraphs if p.text.strip()]
    tables = len(doc.tables)
    print(f"Готово. Параграфов: {len(paras)}, таблиц: {tables}")
    print(f"Сохранено: {DOCX_PATH}")


if __name__ == "__main__":
    main()
