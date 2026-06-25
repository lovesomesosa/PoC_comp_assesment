# -*- coding: utf-8 -*-
"""Добавляет раздел 3.3 в ВКР_Раздел_3.docx (ГОСТ 7.32-2017)."""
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

# ─── Вспомогательные функции ────────────────────────────────────────────────

def _set_run_font(run, name="Times New Roman"):
    rpr = run._r.get_or_add_rPr()
    rfonts = OxmlElement("w:rFonts")
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attr), name)
    rpr.insert(0, rfonts)


def base_paragraph(doc, text="", bold=False, italic=False,
                   align=WD_ALIGN_PARAGRAPH.JUSTIFY,
                   first_indent=True, space_before=0, space_after=0,
                   font_size=14):
    p = doc.add_paragraph()
    p.alignment = align
    fmt = p.paragraph_format
    fmt.line_spacing = Pt(21)
    fmt.space_before = Pt(space_before)
    fmt.space_after  = Pt(space_after)
    fmt.first_line_indent = Cm(1.25) if first_indent else Cm(0)
    if text:
        run = p.add_run(text)
        run.font.name = "Times New Roman"
        run.font.size = Pt(font_size)
        run.bold   = bold
        run.italic = italic
        _set_run_font(run)
    return p


def add_run(para, text, bold=False, italic=False, size=14):
    run = para.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(size)
    run.bold   = bold
    run.italic = italic
    _set_run_font(run)
    return run


def heading(doc, text, space_before=8):
    return base_paragraph(doc, text, bold=True,
                          align=WD_ALIGN_PARAGRAPH.LEFT,
                          first_indent=False,
                          space_before=space_before, space_after=3)


def para(doc, text, first_indent=True, size=14):
    return base_paragraph(doc, text, first_indent=first_indent, font_size=size)


def add_table(doc, headers, rows, caption, caption_num,
              col_widths=None, font_size=11):
    cp = base_paragraph(doc, f"Таблица {caption_num} – {caption}",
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

    hdr = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = h
        hdr[i].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        for pp in hdr[i].paragraphs:
            pp.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pp.paragraph_format.space_before = Pt(1)
            pp.paragraph_format.space_after  = Pt(1)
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


def add_code_block(doc, lines, font_size=10):
    for line in lines:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.line_spacing     = Pt(13)
        p.paragraph_format.space_before     = Pt(0)
        p.paragraph_format.space_after      = Pt(0)
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.left_indent       = Cm(1.0)
        run = p.add_run(line)
        run.font.name = "Courier New"
        run.font.size = Pt(font_size)


def bullet(doc, text, indent_cm=1.25):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    fmt = p.paragraph_format
    fmt.line_spacing      = Pt(21)
    fmt.space_before      = Pt(0)
    fmt.space_after       = Pt(0)
    fmt.left_indent       = Cm(indent_cm)
    fmt.first_line_indent = Cm(-0.5)
    run = p.add_run("– " + text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(14)
    _set_run_font(run)
    return p


# ─── Раздел 3.3 ─────────────────────────────────────────────────────────────

def build_section_3_3(doc):

    doc.add_page_break()
    heading(doc, "3.3 Методология формирования блока технических компетенций (Hard Skills)",
            space_before=0)

    # ── 3.3.1 ────────────────────────────────────────────────────────────────
    heading(doc, "3.3.1 Принципы отбора технических компетенций")

    para(doc,
        "Формирование перечня технических компетенций требовало решения задачи "
        "выбора из широкого множества технологий и инструментов, применяемых "
        "в бэкенд-разработке. В отличие от поведенческих компетенций, "
        "технические навыки подвержены быстрому устареванию: средний "
        "период актуальности конкретного инструмента в ИТ-индустрии "
        "составляет 3–5 лет [3]. Это накладывает ограничение на глубину "
        "специализации модели: чрезмерная детализация в терминах "
        "конкретных версий фреймворков снижает долгосрочную применимость модели.")

    para(doc,
        "Исходя из этого, при отборе технических компетенций применялись "
        "три критерия. Первый критерий — "
        "частота упоминания в актуальных вакансиях: технология включалась "
        "в модель, если она фигурировала не менее чем в 60% вакансий "
        "категории «Backend Developer (Python)» на ведущих российских "
        "площадках трудоустройства по состоянию на начало 2025 года [16]. "
        "Второй критерий — "
        "наличие верифицируемых цифровых артефактов: оценка компетенции "
        "должна быть возможна по существующим рабочим данным "
        "без проведения специализированного тестирования. "
        "Третий критерий — "
        "масштабируемость по уровням: технология должна иметь "
        "естественную прогрессию сложности, позволяющую описать "
        "минимум четыре отличимых уровня владения.")

    para(doc,
        "Дополнительно при формировании индикаторов использовались "
        "официальные технические стандарты и спецификации: "
        "PEP 8 и PEP 20 для Python [9], спецификация REST "
        "(Fielding, 2000) [7], стандарты OCI для контейнеризации [8], "
        "документация CNCF для Kubernetes [17], "
        "RFC 7230–7235 для протокола HTTP [18]. "
        "Обращение к первоисточникам гарантирует, что индикаторы "
        "отражают не конъюнктурные предпочтения, а устойчивые "
        "инженерные принципы.")

    # ── 3.3.2 ────────────────────────────────────────────────────────────────
    heading(doc, "3.3.2 Перечень технических компетенций и их обоснование")

    para(doc,
        "В таблице 3.6 приведены все 15 технических компетенций, "
        "включённых в модель, с указанием основания для их включения "
        "и ключевых нормативных источников, "
        "использованных при формировании индикаторов.")

    h = ["Компетенция", "Обоснование включения",
         "Ключевые источники / стандарты"]
    rows = [
        ["Python",
         "Основной язык разработки в целевой роли; охватывает "
         "синтаксические практики, архитектурные паттерны, "
         "асинхронное программирование",
         "PEP 8, PEP 20, PEP 484 (type hints) [9]"],

        ["SQL и реляционные БД\n(PostgreSQL/MySQL)",
         "Реляционные СУБД применяются в подавляющем большинстве "
         "серверных систем; навык охватывает запросы, схему, "
         "транзакции и оптимизацию",
         "ISO/IEC 9075 (SQL:2016), PostgreSQL Documentation [19]"],

        ["Docker",
         "Контейнеризация является стандартом упаковки и доставки "
         "приложений; навык верифицируется по Dockerfile "
         "и конфигурациям",
         "OCI Image Spec v1.1, Docker Best Practices [8]"],

        ["REST API Design",
         "REST — доминирующий архитектурный стиль API; "
         "правильность дизайна прямо влияет на надёжность "
         "и читаемость интерфейса",
         "Fielding (2000) [7], RFC 7230–7235 [18], "
         "Richardson Maturity Model [20]"],

        ["Message Brokers\n(Kafka / RabbitMQ)",
         "Асинхронный обмен сообщениями критичен для надёжности "
         "распределённых систем; охватывает паттерны DLQ, "
         "idempotency, retry",
         "AMQP 0-9-1 Specification [21], "
         "Apache Kafka Design Documentation [22]"],

        ["Redis / Кэширование",
         "Кэширование — стандартный инструмент повышения "
         "производительности; навык охватывает TTL, "
         "стратегии инвалидации, работу с сессиями",
         "Redis Command Reference [23]"],

        ["Git",
         "Система контроля версий — базовый инструмент "
         "коллективной разработки; навык охватывает "
         "историю, ветвление, разрешение конфликтов",
         "Pro Git Book (Chacon, Straub) [24]"],

        ["CI/CD",
         "Автоматизация сборки и доставки — ключевая DevOps-практика; "
         "верифицируется по конфигурационным файлам "
         "пайплайнов",
         "DORA Metrics Report [25], "
         "GitHub Actions Documentation [26]"],

        ["Linux",
         "Серверная разработка ведётся преимущественно "
         "на Linux-окружениях; навык охватывает "
         "администрирование, сети, процессы",
         "Linux Foundation Training Catalogue [27]"],

        ["Kubernetes",
         "Оркестрация контейнеров — стандарт в production-окружениях; "
         "навык охватывает манифесты, сервисы, "
         "Helm и мониторинг",
         "CNCF Kubernetes Documentation [17]"],

        ["ООП и паттерны\n(SOLID, GoF)",
         "Объектно-ориентированные принципы и паттерны GoF "
         "обеспечивают поддерживаемость кода; "
         "верифицируется через AST-анализ и ревью",
         "Gang of Four (1994) [28], "
         "Martin R.C. Clean Code (2008) [29]"],

        ["Тестирование\n(Unit, Integration, E2E)",
         "Автоматизированное тестирование — обязательная практика "
         "промышленной разработки; охватывает "
         "пирамиду тестов и метрики покрытия",
         "Fowler M. Test Pyramid [30], "
         "Google Testing Blog [31]"],

        ["Микросервисная\nархитектура",
         "Микросервисы — доминирующий архитектурный стиль "
         "крупных систем; охватывает декомпозицию, "
         "межсервисное взаимодействие, устойчивость",
         "Newman S. Building Microservices (2021) [32]"],

        ["Code Review и\nкультура обратной связи",
         "Code review — ключевой процесс обеспечения качества кода; "
         "навык охватывает как техническую точность, "
         "так и качество обратной связи",
         "Google Engineering Practices [12], "
         "Palantir Code Review Best Practices [33]"],

        ["Мониторинг и Observability\n(Grafana, Prometheus, Logging)",
         "Observability — необходимое условие надёжной эксплуатации "
         "системы; охватывает метрики, логи, трассировки "
         "(три столпа наблюдаемости)",
         "CNCF Observability Whitepaper [34], "
         "OpenTelemetry Specification [35]"],
    ]
    add_table(doc, h, rows,
              caption="Технические компетенции модели: обоснование и нормативные источники",
              caption_num="3.6",
              col_widths=[3.8, 5.8, 5.4],
              font_size=10)

    # ── 3.3.3 ────────────────────────────────────────────────────────────────
    heading(doc, "3.3.3 Проектирование уровней владения технической компетенцией")

    para(doc,
        "Каждая из 15 технических компетенций описывается на пяти уровнях: "
        "уровень 0 задаёт минимально необходимые условия для работы "
        "с технологией и используется при оценке кандидатов, "
        "не имеющих опыта; уровни 1–4 соответствуют грейдам "
        "Junior, Middle, Senior и Lead соответственно. "
        "Логика прогрессии едина для всех компетенций блока "
        "и определяется четырьмя качественными переходами.")

    p = base_paragraph(doc, first_indent=True,
                       align=WD_ALIGN_PARAGRAPH.JUSTIFY)
    add_run(p, "Уровень 1 (Junior).", bold=True)
    add_run(p,
        " Специалист воспроизводит типовые решения по образцу, "
        "следует явно заданным инструкциям и принятым соглашениям. "
        "Индикаторы уровня фиксируют наличие базовых артефактов "
        "и отсутствие грубых антипаттернов. "
        "Пороговые значения преимущественно булевы: "
        "наличие/отсутствие конкретной конструкции или файла.")
    p.paragraph_format.line_spacing    = Pt(21)
    p.paragraph_format.first_line_indent = Cm(1.25)

    p = base_paragraph(doc, first_indent=True,
                       align=WD_ALIGN_PARAGRAPH.JUSTIFY)
    add_run(p, "Уровень 2 (Middle).", bold=True)
    add_run(p,
        " Специалист самостоятельно применяет технологию "
        "в нестандартных ситуациях, понимает компромиссы (trade-offs) "
        "и умеет выбирать подход исходя из контекста задачи. "
        "Индикаторы уровня проверяют наличие архитектурных решений "
        "и соблюдение отраслевых практик.")
    p.paragraph_format.line_spacing    = Pt(21)
    p.paragraph_format.first_line_indent = Cm(1.25)

    p = base_paragraph(doc, first_indent=True,
                       align=WD_ALIGN_PARAGRAPH.JUSTIFY)
    add_run(p, "Уровень 3 (Senior).", bold=True)
    add_run(p,
        " Специалист проектирует решения с учётом долгосрочной "
        "поддерживаемости, производительности и масштабируемости. "
        "Активно участвует в техническом ревью, "
        "транслирует экспертизу через комментарии в pull request "
        "и архитектурные обсуждения. "
        "Индикаторы уровня сочетают количественные метрики "
        "и качественные LLM-проверки артефактов.")
    p.paragraph_format.line_spacing    = Pt(21)
    p.paragraph_format.first_line_indent = Cm(1.25)

    p = base_paragraph(doc, first_indent=True,
                       align=WD_ALIGN_PARAGRAPH.JUSTIFY)
    add_run(p, "Уровень 4 (Lead).", bold=True)
    add_run(p,
        " Специалист принимает архитектурные решения на уровне "
        "нескольких команд или всей организации, "
        "задаёт стандарты применения технологии, "
        "создаёт внутренние библиотеки и типовые конфигурации. "
        "Индикаторы уровня фиксируют системообразующие артефакты: "
        "структуру проекта, инфраструктурный код, "
        "вклад в ревью архитектурного характера.")
    p.paragraph_format.line_spacing    = Pt(21)
    p.paragraph_format.first_line_indent = Cm(1.25)

    # ── 3.3.4 — Пример прогрессии ─────────────────────────────────────────────
    heading(doc, "3.3.4 Пример прогрессии уровней: компетенция «Python»")

    para(doc,
        "Для иллюстрации описанной прогрессии рассмотрим компетенцию "
        "hard_python в разрезе всех четырёх уровней. "
        "В таблице 3.7 приведены реальные индикаторы данной компетенции "
        "из эталонного профиля с указанием источника данных, "
        "оператора и порогового значения.")

    h2 = ["Ур.", "ID индикатора", "Описание", "Источник", "Оп.", "Порог"]
    rows2 = [
        ["1\n(Junior)",
         "py_procedural_files",
         "Есть .py файлы с процедурным кодом (функции без классов)",
         "git_ast", "==", "True"],
        ["1\n(Junior)",
         "py_no_type_hints",
         "Нет аннотаций типов",
         "git_ast", "==", "True"],
        ["1\n(Junior)",
         "py_small_file_size",
         "Размер файлов <150 строк",
         "git_files", "<", "150"],
        ["1\n(Junior)",
         "py_no_framework_deps",
         "Нет requirements.txt с зависимостями фреймворков",
         "project_files", "==", "True"],

        ["2\n(Middle)",
         "py_has_classes",
         "Есть классы и наследование в коде",
         "git_ast", "==", "True"],
        ["2\n(Middle)",
         "py_has_framework_deps",
         "Есть requirements.txt с FastAPI/Django/Flask",
         "project_files", "==", "True"],
        ["2\n(Middle)",
         "py_uses_try_except",
         "Используется try/except с конкретными исключениями",
         "git_ast", ">", "0"],
        ["2\n(Middle)",
         "py_has_rest_commits",
         "Есть коммиты с реализацией REST-эндпоинтов",
         "git_commits", "==", "True"],

        ["3\n(Senior)",
         "py_has_async",
         "Есть async def в коде сервисов",
         "git_ast", "==", "True"],
        ["3\n(Senior)",
         "py_type_hints_ratio",
         "Аннотации типов в сигнатурах функций ≥80%",
         "git_ast", "≥", "80%"],
        ["3\n(Senior)",
         "py_has_pydantic",
         "Есть Pydantic-схемы (BaseModel), отдельно от ORM",
         "git_ast", "==", "True"],
        ["3\n(Senior)",
         "py_arch_comments",
         "В PR обсуждает архитектурные решения (≥1 комм.)",
         "pr_comments", "≥", "1"],
        ["3\n(Senior)",
         "py_has_tests_pytest",
         "Есть тесты в папке tests/ с pytest",
         "git_files", "==", "True"],

        ["4\n(Lead)",
         "py_clean_arch_structure",
         "Есть разделение domain/application/infrastructure",
         "git_files", "==", "True"],
        ["4\n(Lead)",
         "py_perf_profiling",
         "Есть профилировочные скрипты или аннотации perf-тестов",
         "git_files", "==", "True"],
        ["4\n(Lead)",
         "py_custom_middleware",
         "Есть кастомные middleware / exception handlers / lifespan",
         "git_ast", "==", "True"],
        ["4\n(Lead)",
         "py_arch_reviews",
         "Проводит архитектурные ревью (≥5 комм. арх. характера)",
         "pr_comments", "≥", "5"],
    ]
    add_table(doc, h2, rows2,
              caption="Индикаторы компетенции hard_python по уровням",
              caption_num="3.7",
              col_widths=[1.3, 3.8, 5.2, 2.0, 0.8, 1.4],
              font_size=9)

    para(doc,
        "Анализ таблицы 3.7 позволяет проследить качественный переход "
        "между уровнями. На уровне 1 индикаторы фиксируют "
        "признаки начинающего разработчика: отсутствие классов, "
        "типизации и фреймворков. На уровне 2 те же признаки "
        "инвертируются: наличие классов, зависимостей и обработки "
        "исключений свидетельствует о переходе к промышленной разработке. "
        "Уровень 3 добавляет качественно новые требования: "
        "асинхронность, строгую типизацию, разделение схем, "
        "участие в архитектурных обсуждениях. "
        "Уровень 4 переходит от кода к архитектуре системы: "
        "чистая архитектура, производительность, стандарты ревью.")

    para(doc,
        "Принципиально важно, что верхние уровни "
        "не отменяют требования нижних — они их расширяют. "
        "Специалист уровня 3 по определению обладает всеми "
        "характеристиками уровней 1 и 2. "
        "Это соответствует кумулятивному принципу, "
        "сформулированному в разделе 3.1.4, "
        "и реализуется в алгоритме оценки через раздельный "
        "подсчёт выполненных индикаторов на ожидаемом "
        "и следующем уровне (параметры met_expected и met_next).")

    # ── 3.3.5 — Источники данных Hard ────────────────────────────────────────
    heading(doc, "3.3.5 Источники данных для технических компетенций")

    para(doc,
        "Блок технических компетенций использует наибольшее "
        "разнообразие источников данных среди трёх блоков модели. "
        "Это обусловлено тем, что техническая деятельность "
        "разработчика оставляет следы во множестве цифровых систем: "
        "репозитории кода, конфигурационные файлы CI/CD, "
        "артефакты сборки, системы ревью. "
        "В таблице 3.8 систематизированы все источники данных, "
        "применяемые в блоке Hard Skills, "
        "с указанием их доли в общем числе индикаторов блока.")

    h3 = ["Источник данных", "Система-источник",
          "Что извлекается", "Кол-во инд.", "% от блока"]
    rows3 = [
        ["git_files",       "Git репозиторий",
         "Наличие и структура файлов проекта\n(Dockerfile, requirements.txt, tests/, etc.)",
         "78", "32%"],
        ["git_ast",         "Git репозиторий\n(статический анализ)",
         "AST-метрики Python-кода:\nклассы, async, type hints, middleware",
         "55", "23%"],
        ["llm_analysis",    "LLM (OpenRouter API)",
         "Качественная оценка PR-описаний,\nкомментариев и документации",
         "28", "12%"],
        ["pr_comments",     "GitHub/GitLab API",
         "Комментарии в pull request:\nколичество, тематика, реакции",
         "25", "10%"],
        ["ci_config",       "Git репозиторий\n(.github/workflows, .gitlab-ci.yml)",
         "Содержимое конфигурационных\nфайлов CI/CD пайплайнов",
         "12", "5%"],
        ["git_commits",     "Git репозиторий",
         "Тексты и структура\nсообщений коммитов",
         "9", "4%"],
        ["project_files",   "Git репозиторий",
         "pyproject.toml, setup.py,\npackage.json и аналоги",
         "7", "3%"],
        ["coverage_reports","CI/CD артефакты",
         "Отчёты о покрытии тестами\n(lcov, coverage.xml)",
         "4", "2%"],
        ["monitoring",      "Prometheus / Grafana",
         "Наличие конфигураций мониторинга\nи алертов",
         "3", "1%"],
        ["Прочие\n(8 источников)", "—",
         "git_branches, git_log, git_diff_stats,\npr_metrics, git_blame и др.",
         "18", "8%"],
    ]
    add_table(doc, h3, rows3,
              caption="Источники данных блока Hard Skills",
              caption_num="3.8",
              col_widths=[3.0, 3.2, 5.0, 1.6, 1.8],
              font_size=10)

    para(doc,
        "Ключевым источником является git_files — статический анализ "
        "структуры репозитория. Это объясняется тем, что наличие "
        "определённых файлов и директорий является надёжным прокси-сигналом "
        "для ряда технических компетенций: "
        "Dockerfile свидетельствует об использовании контейнеризации, "
        "файл конфигурации Prometheus — о настроенном мониторинге, "
        "директория tests/ с pytest — об автоматизированном тестировании. "
        "Второй по значимости источник — git_ast: "
        "статический анализ синтаксического дерева Python-кода "
        "позволяет извлекать структурные метрики "
        "(наличие async/await, аннотации типов, использование Pydantic) "
        "без запуска кода и без необходимости доступа к исполняемой среде.")

    para(doc,
        "Важно отметить роль llm_analysis как источника "
        "для 12% индикаторов блока. "
        "Языковая модель привлекается в случаях, когда "
        "требуется качественная оценка, не поддающаяся "
        "формализации в виде структурного правила: "
        "корректность обоснования архитектурного решения в PR, "
        "содержательность комментариев ревью, "
        "адекватность выбора паттерна контексту задачи. "
        "Такой гибридный подход — автоматические метрики "
        "для количественных характеристик и LLM "
        "для качественных суждений — отличает "
        "разработанную систему от традиционных "
        "методов технического тестирования.")

    # ── Выводы по 3.3 ────────────────────────────────────────────────────────
    heading(doc, "Выводы по разделу 3.3")

    para(doc,
        "В разделе 3.3 изложена методология формирования блока "
        "технических компетенций. Определены три критерия "
        "включения компетенции в модель: частота в вакансиях, "
        "наличие верифицируемых артефактов и масштабируемость уровней. "
        "На основе анализа 15 технических компетенций "
        "составлена таблица нормативных источников для каждой из них. "
        "Описана четырёхуровневая прогрессия: "
        "от воспроизведения по образцу (Junior) "
        "до архитектурного лидерства (Lead). "
        "На примере компетенции hard_python продемонстрировано, "
        "как кумулятивный принцип реализуется через "
        "качественные переходы между уровнями. "
        "Систематизированы 10 типов источников данных блока; "
        "обоснован гибридный подход: "
        "статический анализ для количественных характеристик, "
        "LLM-оценка — для качественных суждений.")


# ─── Список дополнительных источников ────────────────────────────────────────

def add_refs_3_3(doc):
    heading(doc, "Дополнительные источники к разделу 3.3")
    refs = [
        "16. hh.ru / SuperJob. Аналитика вакансий «Backend Developer Python». "
        "– Москва, 2025 [Электронный ресурс]. – URL: https://hh.ru (дата обращения: 15.01.2025).",

        "17. Cloud Native Computing Foundation. Kubernetes Documentation "
        "[Электронный ресурс]. – URL: https://kubernetes.io/docs/ "
        "(дата обращения: 10.02.2025).",

        "18. Fielding R., Reschke J. RFC 7230–7235: Hypertext Transfer Protocol (HTTP/1.1). "
        "– IETF, 2014 [Электронный ресурс]. – URL: https://datatracker.ietf.org/doc/html/rfc7230.",

        "19. PostgreSQL Global Development Group. PostgreSQL 16 Documentation "
        "[Электронный ресурс]. – URL: https://www.postgresql.org/docs/16/ "
        "(дата обращения: 05.02.2025).",

        "20. Richardson L., Amundsen M. RESTful Web APIs. – Sebastopol: O'Reilly, 2013. – 408 p.",

        "21. OASIS. Advanced Message Queuing Protocol (AMQP) Version 0-9-1. "
        "– OASIS, 2012 [Электронный ресурс]. – URL: https://www.amqp.org.",

        "22. Apache Software Foundation. Apache Kafka Design Documentation "
        "[Электронный ресурс]. – URL: https://kafka.apache.org/documentation/ "
        "(дата обращения: 12.02.2025).",

        "23. Redis Ltd. Redis Commands Reference [Электронный ресурс]. "
        "– URL: https://redis.io/commands/ (дата обращения: 12.02.2025).",

        "24. Chacon S., Straub B. Pro Git. 2nd ed. – Apress, 2014. – 574 p. "
        "[Электронный ресурс]. – URL: https://git-scm.com/book.",

        "25. DORA (DevOps Research and Assessment). Accelerate State of DevOps 2023. "
        "– Google Cloud, 2023 [Электронный ресурс]. – "
        "URL: https://dora.dev/research/2023/dora-report/.",

        "26. GitHub, Inc. GitHub Actions Documentation "
        "[Электронный ресурс]. – URL: https://docs.github.com/en/actions "
        "(дата обращения: 15.02.2025).",

        "27. The Linux Foundation. Linux Foundation Training Catalogue 2024 "
        "[Электронный ресурс]. – URL: https://training.linuxfoundation.org.",

        "28. Gamma E., Helm R., Johnson R., Vlissides J. Design Patterns: "
        "Elements of Reusable Object-Oriented Software. – Boston: Addison-Wesley, 1994. – 395 p.",

        "29. Martin R.C. Clean Code: A Handbook of Agile Software Craftsmanship. "
        "– Upper Saddle River: Prentice Hall, 2008. – 431 p.",

        "30. Fowler M. Test Pyramid [Электронный ресурс]. – URL: "
        "https://martinfowler.com/bliki/TestPyramid.html (дата обращения: 01.03.2025).",

        "31. Google Testing Blog [Электронный ресурс]. – URL: "
        "https://testing.googleblog.com (дата обращения: 01.03.2025).",

        "32. Newman S. Building Microservices. 2nd ed. – Sebastopol: O'Reilly, 2021. – 616 p.",

        "33. Palantir Technologies. Code Review Best Practices "
        "[Электронный ресурс]. – URL: https://github.com/palantir/gradle-baseline "
        "(дата обращения: 10.03.2025).",

        "34. CNCF Observability Technical Advisory Group. "
        "Cloud Native Observability Whitepaper. – CNCF, 2022 "
        "[Электронный ресурс]. – URL: https://github.com/cncf/tag-observability.",

        "35. OpenTelemetry Authors. OpenTelemetry Specification v1.26 "
        "[Электронный ресурс]. – URL: https://opentelemetry.io/docs/specs/otel/ "
        "(дата обращения: 20.03.2025).",
    ]
    for ref in refs:
        rp = base_paragraph(doc, ref, first_indent=False,
                            align=WD_ALIGN_PARAGRAPH.JUSTIFY)
        for run in rp.runs:
            run.font.size = Pt(12)
        rp.paragraph_format.line_spacing = Pt(18)
        rp.paragraph_format.space_after  = Pt(0)


# ─── Запуск ─────────────────────────────────────────────────────────────────

def main():
    doc = Document(DOCX_PATH)
    build_section_3_3(doc)
    add_refs_3_3(doc)
    doc.save(DOCX_PATH)
    paras  = len([p for p in doc.paragraphs if p.text.strip()])
    tables = len(doc.tables)
    print(f"Готово. Параграфов: {paras}, таблиц: {tables}")
    print(f"Сохранено: {DOCX_PATH}")


if __name__ == "__main__":
    main()
