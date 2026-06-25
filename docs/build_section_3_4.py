# -*- coding: utf-8 -*-
"""Добавляет раздел 3.4 в ВКР_Раздел_3.docx (ГОСТ 7.32-2017)."""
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
    p = doc.add_paragraph()
    p.alignment = align
    f = p.paragraph_format
    f.line_spacing = Pt(21)
    f.space_before = Pt(sb)
    f.space_after  = Pt(sa)
    f.first_line_indent = Cm(1.25) if fi else Cm(0)
    if text:
        r = p.add_run(text)
        r.font.name = "Times New Roman"
        r.font.size = Pt(sz)
        r.bold = bold
        r.italic = italic
        _font(r)
    return p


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
        for pp in hc[i].paragraphs:
            pp.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pp.paragraph_format.space_before = Pt(1)
            pp.paragraph_format.space_after  = Pt(1)
            for r in pp.runs:
                r.bold = True
                r.font.name = "Times New Roman"
                r.font.size = Pt(fs)
        tc = hc[i]._tc.get_or_add_tcPr()
        s = OxmlElement("w:shd")
        s.set(qn("w:val"), "clear")
        s.set(qn("w:color"), "auto")
        s.set(qn("w:fill"), "D9D9D9")
        tc.append(s)

    for ri, rd in enumerate(rows):
        cells = t.rows[ri + 1].cells
        for ci, ct in enumerate(rd):
            cells[ci].text = ct
            cells[ci].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            for pp in cells[ci].paragraphs:
                pp.alignment = WD_ALIGN_PARAGRAPH.LEFT
                pp.paragraph_format.space_before = Pt(1)
                pp.paragraph_format.space_after  = Pt(1)
                for r in pp.runs:
                    r.font.name = "Times New Roman"
                    r.font.size = Pt(fs)

    bp(doc, "", fi=False, sb=3, sa=3)
    return t


def code(doc, lines, fs=10):
    for line in lines:
        pp = doc.add_paragraph()
        pp.alignment = WD_ALIGN_PARAGRAPH.LEFT
        pp.paragraph_format.line_spacing     = Pt(13)
        pp.paragraph_format.space_before     = Pt(0)
        pp.paragraph_format.space_after      = Pt(0)
        pp.paragraph_format.first_line_indent = Cm(0)
        pp.paragraph_format.left_indent       = Cm(1.0)
        r = pp.add_run(line)
        r.font.name = "Courier New"
        r.font.size = Pt(fs)


def bullet(doc, label, text, sz=14):
    pp = doc.add_paragraph()
    pp.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pp.paragraph_format.line_spacing      = Pt(21)
    pp.paragraph_format.space_before      = Pt(0)
    pp.paragraph_format.space_after       = Pt(0)
    pp.paragraph_format.left_indent       = Cm(1.25)
    pp.paragraph_format.first_line_indent = Cm(-0.5)
    r1 = pp.add_run(label)
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(sz)
    r1.bold = True
    _font(r1)
    r2 = pp.add_run(text)
    r2.font.name = "Times New Roman"
    r2.font.size = Pt(sz)
    _font(r2)


# ─── Раздел 3.4 ─────────────────────────────────────────────────────────────

def build_section_3_4(doc):
    doc.add_page_break()
    h(doc, "3.4 Методология формирования блока процессных компетенций (Process Skills)",
      sb=0)

    # ── 3.4.1 ────────────────────────────────────────────────────────────────
    h(doc, "3.4.1 Обоснование выделения процессных компетенций в отдельный блок")

    p(doc,
      "В традиционных грейдовых матрицах технические навыки и инженерные практики "
      "объединяются в единую категорию, что приводит к двум систематическим проблемам. "
      "Первая — возможность компенсации: специалист с высокими техническими знаниями "
      "может получить завышенную суммарную оценку, маскируя слабые процессные навыки. "
      "Вторая — неверные управленческие выводы: отрицательный результат по суммарной "
      "оценке не позволяет определить, что именно требует развития — технические знания "
      "или дисциплина рабочих процессов, поскольку эти проблемы требуют принципиально "
      "разных корректирующих воздействий.")

    p(doc,
      "Процессные компетенции принципиально отличаются от технических по своей природе. "
      "Технические компетенции характеризуют знание и применение инструментов, "
      "и их оценка по артефактам производится преимущественно через статический анализ "
      "кода и конфигурационных файлов. Процессные компетенции описывают дисциплину "
      "инженерных практик — то, как специалист взаимодействует с командой через "
      "цифровые артефакты жизненного цикла разработки: историю коммитов, "
      "pull request, трекер задач. Оценка процессных компетенций производится "
      "по динамическим данным — временны́м метрикам, частотам событий, "
      "соотношениям, что требует иных методов извлечения данных.")

    p(doc,
      "Выделение процессных компетенций в самостоятельный блок обеспечивает "
      "диагностическую точность: руководитель, получивший результаты оценки, "
      "видит не просто суммарный балл, а структурированный профиль "
      "с раздельными показателями по техническим знаниям и по соблюдению "
      "инженерных практик. Это позволяет адресно формировать план развития "
      "для конкретного специалиста.")

    # ── 3.4.2 ────────────────────────────────────────────────────────────────
    h(doc, "3.4.2 Нормативные источники процессных компетенций")

    p(doc,
      "В отличие от технических компетенций, большинство которых регулируется "
      "формальными стандартами (RFC, ISO, CNCF), процессные компетенции "
      "основываются на сложившихся инженерных практиках, зафиксированных "
      "в признанных публикациях и отраслевых спецификациях. "
      "Ниже перечислены ключевые источники для каждой из восьми "
      "процессных компетенций модели.")

    h_t = ["Компетенция", "Нормативные источники", "Ключевые принципы"]
    rows = [
        ["Git Flow / стратегия ветвления",
         "Driessen V. A Successful Git Branching Model (2010) [11]\n"
         "Hammant P. Trunk Based Development (2019) [36]",
         "Изоляция фич в ветках; защита main/master; "
         "именование веток по типу и ID задачи"],

        ["Качество коммитов",
         "Conventional Commits Spec v1.0 [10]\n"
         "Loeliger J. Version Control with Git (2012) [37]\n"
         "«50/72 rule» (git community convention) [38]",
         "Атомарность; информативное сообщение; "
         "соответствие спецификации; привязка к задаче"],

        ["Работа с Pull Request\n(как автор)",
         "Google Engineering Practices [12]\n"
         "GitHub Blog: How to Write a Great PR [39]\n"
         "DORA Metrics: PR Size (2023) [25]",
         "Размер PR ≤ 400 строк; структурированное описание; "
         "зелёный CI перед ревью; своевременный ответ"],

        ["Code Review:\nреакция автора",
         "Google Engineering Practices [12]\n"
         "Palantir Code Review Best Practices [33]",
         "Скорость реакции; аргументированные возражения; "
         "минимизация циклов ревью"],

        ["Code Review:\nактивность ревьюера",
         "Google Engineering Practices [12]\n"
         "McIntosh S. et al. Code Review Quality (2016) [40]",
         "Содержательные комментарии; своевременное ревью; "
         "выявление архитектурных проблем"],

        ["Актуализация статусов\nв BPM",
         "Agile Alliance. Definition of Done (2021) [41]\n"
         "Atlassian Jira Best Practices [42]",
         "Синхронизация статуса задачи и состояния кода; "
         "комментарий при блокировке; git-интеграция"],

        ["Соблюдение дедлайнов",
         "DeMarco T., Lister T. Peopleware (1999) [43]\n"
         "PMI. PMBOK Guide, 7th ed. (2021) [44]",
         "Заблаговременное предупреждение о рисках; "
         "точность оценки; re-estimation при новых данных"],

        ["Описание задач в BPM",
         "Agile Alliance. Definition of Ready (2021) [41]\n"
         "Cohn M. User Stories Applied (2004) [45]",
         "Полнота постановки; критерии приёмки (DoD/AC); "
         "связи между задачами; оценка трудозатрат"],
    ]
    tbl(doc, h_t, rows,
        cap="Нормативные источники процессных компетенций",
        num="3.9",
        cw=[3.8, 5.6, 5.6],
        fs=10)

    # ── 3.4.3 ────────────────────────────────────────────────────────────────
    h(doc, "3.4.3 Прогрессия уровней процессных компетенций")

    p(doc,
      "Для всех восьми процессных компетенций применяется единая "
      "логика прогрессии уровней, отражающая качественный сдвиг "
      "от «выполнения правила» к «формированию правила»:")

    bullet(doc,
           "Уровень 1 (Junior): ",
           "специалист нарушает базовые инженерные соглашения "
           "или соблюдает их частично. Индикаторы уровня фиксируют "
           "антипаттерны: короткие и неинформативные сообщения коммитов, "
           "отсутствие описания в PR, длительные задержки в обновлении "
           "статусов задач, пропуск дедлайнов без предупреждения.")

    bullet(doc,
           "Уровень 2 (Middle): ",
           "специалист стабильно соблюдает базовые соглашения, "
           "принятые в команде. Антипаттерны единичны или отсутствуют. "
           "Индикаторы фиксируют инверсию признаков уровня 1: "
           "наличие описания PR, своевременный ответ на ревью, "
           "актуальные статусы задач.")

    bullet(doc,
           "Уровень 3 (Senior): ",
           "специалист не только соблюдает соглашения, "
           "но и поднимает планку качества: применяет Conventional Commits "
           "с телом сообщения, структурированные описания PR по шаблону, "
           "заблаговременно сигнализирует о рисках срыва дедлайна. "
           "Начинает вносить вклад в формирование командных практик.")

    bullet(doc,
           "Уровень 4 (Lead): ",
           "специалист формирует и поддерживает стандарты процесса: "
           "создаёт PR-шаблоны и Issue Templates, настраивает branch "
           "protection rules, обеспечивает 100%-е соответствие коммитов "
           "спецификации, систематически обнаруживает архитектурные "
           "проблемы при ревью. Является носителем процессных стандартов "
           "для всей команды.")

    bp(doc, "", fi=False, sb=2)

    p(doc,
      "Принципиальной особенностью процессных компетенций является "
      "то, что большинство их индикаторов представляют собой "
      "количественные метрики, вычисляемые автоматически "
      "из исторических данных. Это обеспечивает высокую "
      "воспроизводимость оценки и устраняет зависимость "
      "от экспертного суждения при измерении данного блока.")

    # ── 3.4.4 ────────────────────────────────────────────────────────────────
    h(doc, "3.4.4 Детальное рассмотрение двух ключевых компетенций")

    p(doc,
      "Для углублённого понимания принципов проектирования "
      "процессных индикаторов рассмотрим детальную прогрессию "
      "двух наиболее значимых компетенций: "
      "качество коммитов и работа с pull request.")

    # Подзаголовок — качество коммитов
    pp2 = bp(doc, fi=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
    ar(pp2, "3.4.4.1  Компетенция proc_commit_quality «Качество коммитов»", bold=True)
    pp2.paragraph_format.line_spacing = Pt(21)

    p(doc,
      "Качество коммитов является одним из наиболее объективно "
      "измеримых процессных навыков: история Git-репозитория "
      "содержит полный и неизменяемый журнал всех сообщений. "
      "Разработанная прогрессия уровней для данной компетенции "
      "представлена в таблице 3.10.")

    h2 = ["Ур.", "Индикатор", "Описание", "Источник", "Оп.", "Порог"]
    rows2 = [
        ["1\n(Junior)", "commit_short_message_ratio",
         "Доля коммитов с сообщением <10 символов",
         "git_commits", "≥", "30%"],
        ["1\n(Junior)", "commit_stoplist_ratio",
         "Доля коммитов из стоп-листа (fix, wip, test, update…)",
         "git_commits", "≥", "20%"],
        ["1\n(Junior)", "commit_large_diff_count",
         "Коммиты с diff >500 строк за месяц",
         "git_diff_stats", "≥", "2"],
        ["1\n(Junior)", "commit_no_action_verb_ratio",
         "Доля коммитов без глагола действия",
         "git_commits", "≥", "50%"],

        ["2\n(Middle)", "commit_stoplist_ratio_l2",
         "Доля коммитов из стоп-листа",
         "git_commits", "<", "10%"],
        ["2\n(Middle)", "commit_long_message_ratio",
         "Доля коммитов с сообщением ≥20 символов",
         "git_commits", "≥", "70%"],
        ["2\n(Middle)", "commit_median_files_changed_l2",
         "Медиана изменённых файлов на коммит",
         "git_diff_stats", "≤", "8"],

        ["3\n(Senior)", "commit_conventional_ratio",
         "Доля коммитов по Conventional Commits (feat:, fix:, chore:…)",
         "git_commits", "≥", "70%"],
        ["3\n(Senior)", "commit_stoplist_ratio_l3",
         "Доля коммитов из стоп-листа",
         "git_commits", "==", "0%"],
        ["3\n(Senior)", "commit_subject_length_ratio",
         "Доля коммитов с subject 50–72 символа (git-стандарт)",
         "git_commits", "≥", "60%"],
        ["3\n(Senior)", "commit_wip_commits",
         "WIP-коммиты в ветках, открытых для PR",
         "git_commits", "==", "0"],

        ["4\n(Lead)", "commit_conventional_ratio_l4",
         "Доля коммитов по Conventional Commits",
         "git_commits", "≥", "95%"],
        ["4\n(Lead)", "commit_multiline_ratio",
         "Доля feat:/fix:-коммитов с multi-line (subject + body)",
         "git_commits", "≥", "30%"],
        ["4\n(Lead)", "commit_footer_issue_ratio",
         "Наличие footer 'Closes #ID' в feat:/fix:-коммитах",
         "git_commits", "≥", "60%"],
        ["4\n(Lead)", "commit_breaking_change_footer",
         "BREAKING CHANGE в footer при ломающих изменениях",
         "git_commits", "==", "100%"],
    ]
    tbl(doc, h2, rows2,
        cap="Прогрессия индикаторов компетенции proc_commit_quality",
        num="3.10",
        cw=[1.3, 4.2, 5.0, 2.0, 0.8, 1.2],
        fs=9)

    p(doc,
      "Уровень 1 фиксирует признаки хаотичных коммитов: "
      "нечитаемые сообщения, «мусорные» коммиты из стоп-листа, "
      "огромные атомарные изменения. Уровень 2 требует устранения "
      "этих антипаттернов. Уровень 3 вводит соответствие "
      "спецификации Conventional Commits [10] и правилу 50/72 [38] — "
      "стандарту длины subject-строки, сложившемуся в git-сообществе. "
      "Уровень 4 достигает полного соответствия спецификации, "
      "включая мультистрочные сообщения с телом и футером, "
      "что является признаком зрелой командной культуры коммитов.")

    # Подзаголовок — PR authoring
    pp3 = bp(doc, fi=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
    ar(pp3, "3.4.4.2  Компетенция proc_pull_request_authoring «Работа с PR (как автор)»",
       bold=True)
    pp3.paragraph_format.line_spacing = Pt(21)

    p(doc,
      "Компетенция описывает качество подготовки pull request "
      "со стороны автора изменений. Данная компетенция охватывает "
      "наибольшее число индикаторов среди всех процессных компетенций (25), "
      "поскольку pull request является центральным артефактом "
      "процесса code review и интегрирует множество инженерных практик: "
      "размер изменений, качество описания, состояние CI, "
      "скорость реакции на замечания. "
      "Таблица 3.11 демонстрирует ключевые индикаторы по уровням.")

    h3 = ["Ур.", "Индикатор", "Описание", "Источник", "Оп.", "Порог"]
    rows3 = [
        ["1\n(Junior)", "pr_no_description_ratio",
         "Доля PR без описания (body ≤10 символов)",
         "pull_requests", "≥", "50%"],
        ["1\n(Junior)", "pr_no_bpm_link_ratio",
         "Доля PR без ссылки на задачу BPM",
         "pull_requests", "≥", "60%"],
        ["1\n(Junior)", "pr_median_lines_changed",
         "Медиана изменённых строк на PR",
         "pull_requests", "≥", "600"],
        ["1\n(Junior)", "pr_red_ci_ratio",
         "Доля PR с красным CI при запросе ревью",
         "ci_pipeline_status", "≥", "20%"],

        ["2\n(Middle)", "pr_description_min_ratio",
         "Доля PR с описанием ≥50 символов",
         "pull_requests", "≥", "70%"],
        ["2\n(Middle)", "pr_median_lines_changed_l2",
         "Медиана изменённых строк на PR",
         "pull_requests", "≤", "400"],
        ["2\n(Middle)", "pr_red_ci_ratio_l2",
         "Доля PR с красным CI при запросе ревью",
         "ci_pipeline_status", "<", "5%"],
        ["2\n(Middle)", "pr_author_response_hours_l2",
         "Медиана времени ответа автора на комментарий",
         "pr_comments", "≤", "8 ч"],

        ["3\n(Senior)", "pr_description_structured_ratio",
         "Доля PR с описанием ≥150 символов",
         "pull_requests", "≥", "90%"],
        ["3\n(Senior)", "pr_bpm_link_ratio_l3",
         "Доля PR со ссылкой на BPM-задачу",
         "pull_requests", "==", "100%"],
        ["3\n(Senior)", "pr_median_lines_changed_l3",
         "Медиана изменённых строк на PR",
         "pull_requests", "≤", "250"],
        ["3\n(Senior)", "pr_red_ci_ratio_l3",
         "Доля PR с красным CI при запросе ревью",
         "ci_pipeline_status", "==", "0%"],
        ["3\n(Senior)", "pr_draft_pr_usage",
         "Использование Draft PR до финального ревью",
         "pull_requests", "≥", "1"],

        ["4\n(Lead)", "pr_description_template_ratio",
         "Доля PR с описанием ≥300 символов",
         "pull_requests", "≥", "90%"],
        ["4\n(Lead)", "pr_median_lines_changed_l4",
         "Медиана изменённых строк на PR",
         "pull_requests", "≤", "150"],
        ["4\n(Lead)", "pr_first_cycle_merge_ratio",
         "Доля PR, смёрженных с первого цикла ревью",
         "pr_reviews", "≥", "60%"],
        ["4\n(Lead)", "pr_template_contribution",
         "Наличие PR-шаблона (.github/PULL_REQUEST_TEMPLATE.md)",
         "git_files", "==", "True"],
    ]
    tbl(doc, h3, rows3,
        cap="Ключевые индикаторы компетенции proc_pull_request_authoring по уровням",
        num="3.11",
        cw=[1.3, 4.5, 4.8, 2.5, 0.8, 1.1],
        fs=9)

    p(doc,
      "Особого внимания заслуживает динамика порогового значения "
      "индикатора размера PR: медиана изменённых строк снижается "
      "с 600 строк на уровне Junior до 150 строк на уровне Lead. "
      "Это отражает принцип, сформулированный в исследованиях "
      "эффективности code review: PR размером более 400 строк "
      "снижает качество ревью, поскольку рецензент теряет "
      "способность удерживать весь контекст изменений [40]. "
      "Специалист Lead-уровня не только сам соблюдает этот принцип, "
      "но и создаёт инфраструктуру (PR-шаблоны, branch protection rules), "
      "обеспечивающую его соблюдение всей командой.")

    # ── 3.4.5 ────────────────────────────────────────────────────────────────
    h(doc, "3.4.5 Источники данных процессных компетенций")

    p(doc,
      "Блок процессных компетенций использует данные из четырёх "
      "основных подсистем: системы контроля версий (Git), "
      "системы code review (GitHub/GitLab), "
      "системы управления задачами (BPM-трекер, например Jira) "
      "и CI/CD-пайплайна. В таблице 3.12 приведена "
      "систематизация источников данных блока.")

    h4 = ["Источник данных", "Подсистема",
          "Извлекаемые данные", "Кол-во инд."]
    rows4 = [
        ["git_commits",       "Git репозиторий",
         "Тексты сообщений коммитов, даты, авторы",   "30"],
        ["git_branches",      "Git репозиторий",
         "Имена веток, даты создания/удаления, "
         "наличие MR/PR",                             "18"],
        ["git_diff_stats",    "Git репозиторий",
         "Статистика изменений: кол-во файлов и строк на коммит",   "7"],
        ["git_log",           "Git репозиторий",
         "История merge/rebase, тип слияния ветки",    "4"],
        ["pull_requests",     "GitHub/GitLab API",
         "Размер PR, описание, статус CI, даты",      "18"],
        ["pr_comments",       "GitHub/GitLab API",
         "Комментарии, их длина, тип, автор, дата",   "20"],
        ["pr_reviews",        "GitHub/GitLab API",
         "Решения ревью (Approve/Request Changes), "
         "кол-во циклов",                             "17"],
        ["pr_review_cycles",  "GitHub/GitLab API",
         "Количество циклов ревью на PR",              "3"],
        ["ci_pipeline_status","CI/CD (GitHub Actions,\nGitLab CI)",
         "Статус пайплайна на момент создания PR",     "3"],
        ["bpm_task_history",  "BPM-трекер\n(Jira/YouTrack)",
         "История переходов статусов задач, даты",    "12"],
        ["bpm_tasks",         "BPM-трекер",
         "Описание задач, поля DoD/AC, длина текста",  "9"],
        ["bpm_comments",      "BPM-трекер",
         "Комментарии в задачах, их содержание",      "10"],
        ["bpm_estimates",     "BPM-трекер",
         "Story Points / часы: оценка vs факт",        "7"],
        ["bpm_links",         "BPM-трекер",
         "Связи между задачами (blocks, relates to)",  "5"],
        ["bpm_task_fields",   "BPM-трекер",
         "Поля Priority, Component, Fix Version",      "5"],
        ["bpm_config",        "BPM-трекер\n(конфигурация)",
         "Настройки git-интеграции для автоперехода",  "1"],
        ["git_files",         "Git репозиторий",
         "PR-шаблоны, Issue Templates",                "2"],
    ]
    tbl(doc, h4, rows4,
        cap="Источники данных блока Process Skills",
        num="3.12",
        cw=[3.2, 3.4, 5.6, 1.8],
        fs=10)

    p(doc,
      "Важно отметить, что блок процессных компетенций "
      "является единственным, полностью свободным от LLM-анализа: "
      "все 164 индикатора блока оцениваются детерминированными "
      "числовыми правилами. Это стало возможным благодаря тому, "
      "что процессные компетенции по своей природе хорошо "
      "формализуются в виде временны́х и частотных метрик: "
      "доля, медиана, количество событий. "
      "Отсутствие LLM-компонента обеспечивает полную "
      "воспроизводимость оценки процессного блока: "
      "повторный запуск на тех же данных всегда даёт "
      "идентичный результат.")

    # ── Выводы ────────────────────────────────────────────────────────────────
    h(doc, "Выводы по разделу 3.4")

    p(doc,
      "В разделе 3.4 обоснована необходимость выделения процессных "
      "компетенций в самостоятельный блок: раздельная диагностика "
      "технических знаний и дисциплины процессов обеспечивает "
      "адресность рекомендаций по развитию. "
      "Сформирован перечень из восьми процессных компетенций "
      "с привязкой каждой к нормативным источникам — "
      "признанным отраслевым спецификациям и практикам. "
      "Описана единая четырёхуровневая прогрессия: "
      "от нарушения базовых соглашений (уровень 1) "
      "до формирования командных стандартов (уровень 4). "
      "На примере компетенций proc_commit_quality "
      "и proc_pull_request_authoring "
      "продемонстрирована конкретная реализация прогрессии "
      "через реальные индикаторы эталонного профиля. "
      "Систематизированы 17 источников данных блока; "
      "обоснована детерминированность оценки "
      "процессных компетенций без применения LLM.")

    # ── Дополнительные источники ──────────────────────────────────────────────
    h(doc, "Дополнительные источники к разделу 3.4")
    refs = [
        "36. Hammant P. Trunk Based Development: A Source-Control Branching Model "
        "[Электронный ресурс]. – URL: https://trunkbaseddevelopment.com "
        "(дата обращения: 12.02.2025).",

        "37. Loeliger J., McCullough M. Version Control with Git. 2nd ed. "
        "– Sebastopol: O'Reilly Media, 2012. – 456 p.",

        "38. Tpope. A Note About Git Commit Messages [Электронный ресурс]. "
        "– URL: https://tbaggery.com/2008/04/19/a-note-about-git-commit-messages.html "
        "(дата обращения: 10.02.2025). – 2008.",

        "39. GitHub Blog. How to Write the Perfect Pull Request "
        "[Электронный ресурс]. – URL: https://github.blog/2015-01-21-how-to-write-the-perfect-pull-request/ "
        "(дата обращения: 14.02.2025).",

        "40. McIntosh S., Kamei Y., Adams B., Hassan A.E. The Impact of Code Review "
        "Coverage and Code Review Participation on Software Quality // "
        "Proceedings of the 11th Working Conference on Mining Software Repositories. "
        "– ACM, 2014. – P. 192–201.",

        "41. Agile Alliance. Agile Glossary: Definition of Done; Definition of Ready "
        "[Электронный ресурс]. – URL: https://www.agilealliance.org/glossary/ "
        "(дата обращения: 20.02.2025). – 2021.",

        "42. Atlassian. Jira Software Best Practices [Электронный ресурс]. "
        "– URL: https://www.atlassian.com/software/jira/guides "
        "(дата обращения: 22.02.2025).",

        "43. DeMarco T., Lister T. Peopleware: Productive Projects and Teams. "
        "3rd ed. – New York: Addison-Wesley, 2013. – 272 p.",

        "44. Project Management Institute. A Guide to the Project Management Body "
        "of Knowledge (PMBOK Guide). 7th ed. – PMI, 2021. – 370 p.",

        "45. Cohn M. User Stories Applied: For Agile Software Development. "
        "– Boston: Addison-Wesley, 2004. – 268 p.",
    ]
    for ref in refs:
        rp = bp(doc, ref, fi=False,
                align=WD_ALIGN_PARAGRAPH.JUSTIFY, sz=12)
        rp.paragraph_format.line_spacing = Pt(18)
        rp.paragraph_format.space_after  = Pt(0)


# ─── Запуск ─────────────────────────────────────────────────────────────────

def main():
    doc = Document(DOCX_PATH)
    build_section_3_4(doc)
    doc.save(DOCX_PATH)
    paras  = len([pp for pp in doc.paragraphs if pp.text.strip()])
    tables = len(doc.tables)
    print(f"Готово. Параграфов: {paras}, таблиц: {tables}")
    print(f"Сохранено: {DOCX_PATH}")


if __name__ == "__main__":
    main()
