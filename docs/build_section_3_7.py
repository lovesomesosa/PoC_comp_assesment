# -*- coding: utf-8 -*-
"""Добавляет раздел 3.7 в ВКР_Раздел_3.docx (ГОСТ 7.32-2017)."""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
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


def ar(para, text, bold=False, italic=False, sz=14, mono=False):
    r = para.add_run(text)
    fname = "Courier New" if mono else "Times New Roman"
    r.font.name = fname
    r.font.size = Pt(sz)
    r.bold = bold; r.italic = italic
    rpr = r._r.get_or_add_rPr()
    rf = OxmlElement("w:rFonts")
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rf.set(qn(a), fname)
    rpr.insert(0, rf)
    return r


def h(doc, text, sb=8):
    return bp(doc, text, bold=True,
              align=WD_ALIGN_PARAGRAPH.LEFT, fi=False, sb=sb, sa=3)


def p(doc, text, fi=True, sz=14):
    return bp(doc, text, fi=fi, sz=sz)


def code_block(doc, lines):
    """Блок кода: Courier New 11pt, без отступа."""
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

def build_section_3_7(doc):

    h(doc, "3.7 Агентная архитектура системы оценки", sb=12)

    p(doc,
      "Система оценки компетенций реализована на основе агентного архитектурного паттерна, "
      "при котором каждый этап обработки данных инкапсулирован в отдельный программный "
      "агент с единственной чётко определённой обязанностью. Настоящий подраздел описывает "
      "проектные решения, определившие данный выбор, структуру базового класса Agent, "
      "назначение и интерфейс каждого агента, а также схему координации агентов через "
      "компонент Orchestrator.")

    # ── 3.7.1 ───────────────────────────────────────────────────────────────
    h(doc, "3.7.1 Обоснование агентного подхода")

    p(doc,
      "На начальном этапе проектирования рассматривалась монолитная реализация: единый "
      "скрипт последовательно считывает данные, вычисляет метрики, вызывает LLM, собирает "
      "профиль и выполняет сопоставление с эталоном. Данный подход прост в реализации, "
      "однако обладает рядом системных недостатков.")

    problems = [
        ("Смешение ответственностей",
         "Логика извлечения метрик, LLM-вызовов и агрегации данных сосредоточена "
         "в одном модуле, что затрудняет тестирование и локализацию ошибок"),
        ("Жёсткая связанность режимов",
         "Переключение между режимом rules (детерминированным) и режимом llm "
         "требует условных ветвлений по всему коду, а не в единой точке"),
        ("Трудность расширения",
         "Добавление нового источника данных или нового этапа обработки "
         "требует модификации единого модуля с риском регрессии"),
        ("Отсутствие изолированной тестируемости",
         "Невозможно протестировать шаг сопоставления с эталоном без "
         "запуска всей цепочки извлечения данных"),
    ]

    tbl(doc,
        ["Проблема монолитного подхода", "Следствие для системы оценки"],
        problems,
        "Недостатки монолитной реализации и их следствия",
        "3.21",
        cw=[5.5, 10.5],
        fs=11)

    p(doc,
      "Агентный паттерн устраняет перечисленные недостатки через инкапсуляцию каждого "
      "этапа в самодостаточную единицу обработки. В настоящей работе агент определяется "
      "как программный компонент, удовлетворяющий следующим свойствам: (1) единственная "
      "ответственность — агент выполняет ровно один тип преобразования данных; "
      "(2) стандартизированный интерфейс — все агенты принимают словарь (dict) и возвращают "
      "словарь (dict); (3) поддержка режимов — каждый агент функционирует как в "
      "детерминированном режиме rules, так и в LLM-режиме llm, выбираемом при инициализации; "
      "(4) асинхронная семантика — метод process() объявлен как async, что позволяет "
      "интегрировать агентов в асинхронный пайплайн [66, 67].")

    # ── 3.7.2 ───────────────────────────────────────────────────────────────
    h(doc, "3.7.2 Базовый класс Agent")

    p(doc,
      "Все агенты системы наследуют от абстрактного базового класса Agent, определённого "
      "в модуле src/agents/base.py. Базовый класс обеспечивает единый интерфейс и "
      "принуждает каждого наследника реализовать абстрактный метод process().")

    code_block(doc, [
        "# src/agents/base.py",
        "from abc import ABC, abstractmethod",
        "",
        "class Agent(ABC):",
        '    """Абстрактный агент с поддержкой режимов rules/llm."""',
        "",
        "    def __init__(self, name: str, mode: str = \"rules\"):",
        "        self.name = name",
        '        self.mode = mode  # "rules" или "llm"',
        "",
        "    @abstractmethod",
        "    async def process(self, input_data: dict) -> dict:",
        '        """Обработка входных данных, возврат структурированного результата."""',
        "        pass",
    ])

    p(doc,
      "Атрибут name используется для идентификации агента в логах и отладочном выводе. "
      "Атрибут mode принимает значение «rules» (детерминированная логика, не требует API-ключа) "
      "или «llm» (вызов языковой модели через API). Выбор режима осуществляется единообразно "
      "при инициализации Orchestrator'а и транслируется во все дочерние агенты, что "
      "обеспечивает согласованность поведения системы без разрозненных условных проверок.")

    agent_iface = [
        ("Agent (base.py)",
         "name: str, mode: str",
         "process(input_data: dict) → dict",
         "Определяет контракт для всех агентов"),
        ("MetricExtractor",
         "git_data, bpm_data, hr_data, author_id",
         "indicators: {indicator_id: value}",
         "Детерминированное извлечение метрик из Git и BPM"),
        ("TextAnalyzer",
         "indicator_id, prompt, artifacts_text",
         "score, confidence, reasoning, evidence_refs",
         "LLM-оценка качества текстовых артефактов"),
        ("ProfilingAgent",
         "auto_indicators, llm_indicators, hr_indicators",
         "profile: {indicators, profile_generated_at}",
         "Слияние трёх потоков индикаторов в единый профиль"),
        ("MatchingAgent",
         "etalon, profile, expected_grade",
         "overall_score, skills, meets_threshold",
         "Сопоставление профиля с эталоном по всем 29 компетенциям"),
    ]

    tbl(doc,
        ["Агент", "Входные данные (ключи dict)", "Выходные данные (ключи dict)", "Назначение"],
        agent_iface,
        "Интерфейсы агентов системы оценки",
        "3.22",
        cw=[3.5, 4.5, 4.5, 3.5],
        fs=10)

    # ── 3.7.3 ───────────────────────────────────────────────────────────────
    h(doc, "3.7.3 MetricExtractor — агент извлечения метрик")

    p(doc,
      "MetricExtractor реализует первый этап пайплайна: детерминированное извлечение "
      "числовых и булевых показателей из входных данных git_data и bpm_data. "
      "Агент не использует вероятностные модели ни в одном из режимов: "
      "значение mode не влияет на результат, поскольку все метрики вычисляются "
      "по строгим алгоритмическим правилам.")

    p(doc,
      "Входные данные структурированы следующим образом: git_data содержит поля files "
      "(структура репозитория), commits (список коммитов с сообщениями и статистикой), "
      "ast_metrics (результаты AST-анализа Python-кода), branches (список веток), "
      "pull_requests (список PR с метаданными); bpm_data содержит tasks, estimates, "
      "comments, task_history и links из системы управления задачами.")

    p(doc,
      "Выходными данными является словарь {indicator_id: value}, где ключи — "
      "идентификаторы индикаторов из эталонного профиля, а значения — числовые или "
      "булевые результаты проверки. Примеры вычисляемых метрик с формулами:")

    metrics_examples = [
        ("commit_conventional_ratio",
         "git_commits",
         "Доля коммитов, соответствующих Conventional Commits",
         "conventional / total_commits × 100",
         "Число",
         "% (0–100)"),
        ("commit_short_message_ratio",
         "git_commits",
         "Доля коммитов с сообщением менее 10 символов",
         "short_messages / total_commits × 100",
         "Число",
         "% (0–100)"),
        ("py_type_hints_ratio",
         "git_ast",
         "Доля Python-функций с аннотациями типов",
         "typed_functions / total_functions",
         "Число",
         "float (0–1)"),
        ("pr_description_min_ratio",
         "pull_requests",
         "Доля PR с описанием ≥ 50 символов",
         "pr_with_body / total_pr × 100",
         "Число",
         "% (0–100)"),
        ("pr_no_description_ratio",
         "pull_requests",
         "Доля PR без содержательного описания",
         "pr_without_body / total_pr × 100",
         "Число",
         "% (0–100)"),
        ("pr_median_lines_changed",
         "pull_requests",
         "Медиана строк (добавлено + удалено) per PR",
         "median(lines_added + lines_deleted) for each PR",
         "Число",
         "строк"),
        ("git_feature_branches_ratio",
         "git_branches",
         "Доля веток с именем формата feature/*, fix/*",
         "branches_with_prefix / total_branches × 100",
         "Число",
         "% (0–100)"),
        ("bpm_estimation_accuracy",
         "bpm_estimates",
         "Точность оценки задач (estimate / time_spent)",
         "mean(estimate / actual_time) для задач кандидата",
         "Число",
         "ratio"),
        ("pr_has_tests_ratio",
         "pull_requests",
         "Доля PR, затрагивающих тестовые файлы",
         "pr_with_test_files / total_pr × 100",
         "Число",
         "% (0–100)"),
        ("py_has_async",
         "git_ast",
         "Наличие async-функций в Python-коде",
         "ast_metrics.async_functions_count > 0",
         "Булево",
         "bool"),
    ]

    tbl(doc,
        ["Метрика", "Источник", "Смысл", "Формула", "Тип", "Ед."],
        metrics_examples,
        "Примеры метрик, вычисляемых агентом MetricExtractor",
        "3.23",
        cw=[3.5, 2.5, 4.0, 4.5, 1.5, 1.5],
        fs=10)

    p(doc,
      "Итоговый словарь indicators MetricExtractor'а содержит значения для всех "
      "автоматических индикаторов эталона (374 индикатора, 28 источников). Индикаторы "
      "с источниками llm_analysis и hr_interview не вычисляются MetricExtractor'ом — "
      "они заполняются на последующих этапах агентом TextAnalyzer и из hr_data соответственно.")

    # ── 3.7.4 ───────────────────────────────────────────────────────────────
    h(doc, "3.7.4 TextAnalyzer — агент качественного анализа")

    p(doc,
      "TextAnalyzer реализует второй этап пайплайна: оценку качества текстовых "
      "артефактов разработчика с помощью языковой модели. Агент вызывается по одному разу "
      "для каждого индикатора с data_source == \"llm_analysis\" (46 индикаторов) и "
      "возвращает структурированный результат с оценкой и аргументацией.")

    p(doc,
      "Ключевым проектным решением является разделение логики по режиму mode. "
      "В режиме «rules» агент вызывает детерминированную заглушку _llm_stub(), "
      "которая возвращает предзаданные результаты по словарю известных "
      "indicator_id или значение по умолчанию. Режим «rules» используется при "
      "разработке, тестировании и верификации на синтетических данных без необходимости "
      "реального API-ключа. В режиме «llm» агент делегирует вызов функции call_llm() "
      "из модуля src/llm_client.py, которая отправляет HTTP-запрос к OpenRouter API.")

    p(doc,
      "Структура вызова LLM задаётся параметром llm_prompt каждого индикатора в эталоне. "
      "Промпт содержит плейсхолдер {artifacts}, который заменяется текстом артефактов "
      "разработчика перед отправкой. Системная роль LLM фиксирует требуемый формат ответа: "
      "JSON-объект с обязательными полями indicator_id, score (bool), confidence (float), "
      "reasoning (str), evidence_refs (list). Температура генерации установлена в 0.2 "
      "для минимизации вариативности ответов при повторных запросах [68].")

    p(doc,
      "Выходные данные TextAnalyzer'а для каждого индикатора:")

    code_block(doc, [
        "{",
        '    "agent_name": "text_analyzer",',
        '    "indicator_id": "pr_description_quality_l2",',
        '    "score": true,           # bool: выполнен ли критерий',
        '    "confidence": 0.82,      # float [0, 1]: уверенность LLM',
        '    "reasoning": "PR #142 содержит секцию What, Why, How; артефакты прикреплены.",',
        '    "evidence_refs": ["PR#142", "PR#138"],   # ссылки на артефакты',
        '    "mode": "llm"',
        "}",
    ])

    p(doc,
      "Orchestrator сохраняет полный результат TextAnalyzer'а в llm_details для "
      "последующего включения в employee_profile.json, а для ProfilingAgent передаёт "
      "только значение score (bool) — упрощённый вид, единообразный с автоматическими "
      "метриками и HR-ответами.")

    # ── 3.7.5 ───────────────────────────────────────────────────────────────
    h(doc, "3.7.5 ProfilingAgent — агент сборки профиля")

    p(doc,
      "ProfilingAgent реализует третий этап пайплайна: объединение трёх потоков "
      "индикаторов в единый словарь фактического профиля разработчика. "
      "Логика агента намеренно проста: он не вычисляет значения индикаторов, "
      "а лишь агрегирует готовые результаты предыдущих шагов.")

    p(doc,
      "Слияние выполняется через последовательное применение метода update() к "
      "результирующему словарю:")

    code_block(doc, [
        "all_indicators = {}",
        "all_indicators.update(auto_indicators)   # 1. автоматические метрики",
        "all_indicators.update(llm_indicators)    # 2. LLM-оценки (перезаписывают)",
        "all_indicators.update(hr_indicators)     # 3. HR-ответы (перезаписывают)",
    ])

    p(doc,
      "Порядок слияния (auto → llm → hr) определяет приоритет при коллизии ключей: "
      "если один и тот же indicator_id присутствует в нескольких потоках, сохраняется "
      "значение из более позднего потока. На практике коллизий не возникает, поскольку "
      "каждый индикатор в эталоне имеет единственный data_source. Тем не менее "
      "порядок зафиксирован явно, что делает поведение агента предсказуемым при "
      "возможных расширениях модели.")

    p(doc,
      "Выходные данные ProfilingAgent'а:")

    code_block(doc, [
        "{",
        '    "agent_name": "profiling_agent",',
        '    "profile": {',
        '        "indicators": {          # {indicator_id: value}',
        '            "commit_conventional_ratio": 87.5,',
        '            "py_type_hints_ratio": 0.63,',
        '            "pr_description_quality_l2": true,',
        '            "CP-J-1": true,',
        '            ...                  # 531 ключей',
        '        },',
        '        "profile_generated_at": "2025-06-15T14:23:07"',
        '    }',
        "}",
    ])

    # ── 3.7.6 ───────────────────────────────────────────────────────────────
    h(doc, "3.7.6 MatchingAgent — агент сопоставления с эталоном")

    p(doc,
      "MatchingAgent реализует четвёртый и завершающий этап пайплайна: "
      "сопоставление сформированного профиля с эталоном и вычисление итогового балла. "
      "Агент делегирует вычисление балла отдельной чистой функции evaluate_skill() "
      "из модуля src/evaluate.py (проектирование данного алгоритма описано в "
      "подразделе 3.8), а сам отвечает исключительно за агрегацию результатов "
      "по всем 29 компетенциям.")

    p(doc,
      "Для каждой компетенции из эталона вызывается evaluate_skill(skill, indicators, grade) "
      "и результат сохраняется в skills_result[sid]. Итоговый балл вычисляется как "
      "среднеарифметическое skill_score по всем компетенциям:")

    code_block(doc, [
        "avg = sum(s[\"skill_score\"] for s in skills_result.values()) / len(skills_result)",
        "overall_score = round(avg * 100, 2)   # в процентах, [0, 100]",
    ])

    p(doc,
      "Выходные данные MatchingAgent'а включают: overall_score (совокупный балл в процентах), "
      "skills (словарь результатов по каждой компетенции), meets_threshold (постоянное "
      "пороговое значение MEETS_THRESHOLD = 0.7, то есть 70 %, при котором компетенция "
      "считается выполненной).")

    # ── 3.7.7 ───────────────────────────────────────────────────────────────
    h(doc, "3.7.7 Orchestrator — координатор агентов")

    p(doc,
      "Orchestrator не является агентом в смысле паттерна: он не реализует интерфейс "
      "Agent и не преобразует данные самостоятельно. Его роль — координация запуска "
      "агентов в правильной последовательности, передача промежуточных данных и "
      "формирование итогового ответа. Orchestrator инициализирует все четыре агента "
      "с одним и тем же значением mode, обеспечивая согласованность поведения системы.")

    p(doc,
      "Последовательность вызовов агентов в методе Orchestrator.run():")

    steps = [
        ("1", "MetricExtractor.process()",
         "{git_data, bpm_data, hr_data, author_id}",
         "auto_indicators: {indicator_id: value}"),
        ("2", "TextAnalyzer.process() × N",
         "Для каждого из 46 llm-индикаторов: "
         "{indicator_id, prompt, artifacts_text}",
         "llm_indicators: {indicator_id: bool}\n"
         "llm_details: {indicator_id: {score, confidence, reasoning, refs}}"),
        ("3", "ProfilingAgent.process()",
         "{auto_indicators, llm_indicators,\n hr_data.answers, timestamp}",
         "profile: {indicators, profile_generated_at}"),
        ("4", "MatchingAgent.process()",
         "{etalon, profile, expected_grade}",
         "overall_score, skills, meets_threshold"),
    ]

    tbl(doc,
        ["Шаг", "Вызываемый агент", "Входные данные", "Выходные данные"],
        steps,
        "Последовательность вызовов агентов в Orchestrator.run()",
        "3.24",
        cw=[0.8, 3.5, 5.7, 5.5],
        fs=10)

    p(doc, "Схема потока данных между компонентами системы (рисунок 3.1):")

    # ASCII-диаграмма потока данных
    diagram_lines = [
        " ┌──────────────┐  ┌──────────────┐  ┌────────────────────┐",
        " │   git_data   │  │   bpm_data   │  │  hr_data / artifacts│",
        " └──────┬───────┘  └──────┬───────┘  └─────────┬──────────┘",
        "        │                 │                     │           ",
        "        └─────────────────┼─────────────────────┘           ",
        "                          │                                  ",
        "               ┌──────────▼─────────┐                       ",
        "               │  MetricExtractor   │   src/agents/         ",
        "               │  (374 индикатора)  │   metric_extractor.py ",
        "               └──────────┬─────────┘                       ",
        "                          │ auto_indicators                  ",
        "          ┌───────────────┤                                  ",
        "          │               │      ┌────────────────────────┐  ",
        "          │     ┌─────────▼──┐   │     TextAnalyzer       │  ",
        "          │     │            ◄───┤  (46 LLM-индикаторов,  │  ",
        "          │     │  Profiling │   │   OpenRouter API)      │  ",
        "          │     │   Agent    │   └────────────────────────┘  ",
        "          │     │            │                               ",
        "  hr_data.answers            │                               ",
        "   (HR-ответы)  └─────┬──────┘                              ",
        "                      │ profile.indicators                   ",
        "               ┌──────▼──────────┐                          ",
        "               │  MatchingAgent  │   src/agents/            ",
        "               │  (29 компетен.) │   matching_agent.py      ",
        "               └──────┬──────────┘                          ",
        "                      │                                      ",
        "               ┌──────▼──────────┐                          ",
        "               │ evaluation_     │                           ",
        "               │ result.json     │                           ",
        "               └─────────────────┘                          ",
    ]

    code_block(doc, diagram_lines)

    p(doc,
      "Все вызовы агентов выполняются с использованием механизма async/await языка Python. "
      "Метод process() каждого агента является корутиной (async def), что позволяет "
      "Orchestrator'у в перспективе запускать независимые вызовы TextAnalyzer параллельно "
      "(через asyncio.gather()) без изменения интерфейсов агентов. "
      "В текущей реализации вызовы TextAnalyzer выполняются последовательно во избежание "
      "превышения лимитов API OpenRouter, однако архитектура не препятствует "
      "параллельному запуску [67].")

    p(doc,
      "Точка входа в систему — функция asyncio.run(orchestrator.run(...)) в модуле "
      "main.py. Это единственная точка, где синхронный контекст передаёт управление "
      "асинхронному пайплайну агентов, что соответствует рекомендуемому паттерну "
      "взаимодействия синхронного и асинхронного кода в Python [69].")

    # ── 3.7.8 ───────────────────────────────────────────────────────────────
    h(doc, "3.7.8 Итоги архитектурных решений")

    p(doc,
      "Агентная архитектура системы оценки обеспечивает следующие качественные "
      "характеристики. Модульность: каждый агент может быть заменён или расширен "
      "независимо; добавление нового источника данных требует изменения только "
      "MetricExtractor'а. Тестируемость: каждый агент тестируется изолированно "
      "с подготовленными входными данными без запуска всего пайплайна. "
      "Режимная гибкость: переключение между режимами rules и llm осуществляется "
      "единственным параметром конструктора Orchestrator'а. Расширяемость: "
      "добавление нового агента (например, для интеграции с внешним API оценки кода) "
      "не изменяет интерфейсы существующих агентов.")

    p(doc,
      "Выбор агентного паттерна вместо монолитной реализации согласуется с "
      "принципом единственной ответственности (Single Responsibility Principle) "
      "объектно-ориентированного проектирования [70] и принципом разделения "
      "обязанностей (Separation of Concerns) [71]. Применение данных принципов "
      "в контексте пайплайна обработки данных является рекомендованной практикой "
      "при проектировании сложных ML-систем [72].")

    # ── Список источников ───────────────────────────────────────────────────
    h(doc, "Источники к разделу 3.7", sb=10)

    refs = [
        ("66", "Hewitt C. Actor Model of Computation // arXiv:1008.1459. – 2010."),
        ("67", "Python Software Foundation. asyncio — Asynchronous I/O [Электронный ресурс]. – "
               "URL: https://docs.python.org/3/library/asyncio.html (дата обращения: 01.04.2025)."),
        ("68", "OpenRouter. API Reference [Электронный ресурс]. – "
               "URL: https://openrouter.ai/docs (дата обращения: 01.04.2025)."),
        ("69", "Beazley D., Jones B. K. Python Cookbook. 3rd ed. – Sebastopol: O'Reilly, 2013. – 706 p."),
        ("70", "Martin R. C. Clean Code: A Handbook of Agile Software Craftsmanship. – "
               "Upper Saddle River: Prentice Hall, 2009. – 431 p."),
        ("71", "Dijkstra E. W. On the role of scientific thought // Selected Writings on Computing. – "
               "New York: Springer, 1982. – P. 60–66."),
        ("72", "Sculley D. et al. Hidden Technical Debt in Machine Learning Systems // "
               "Advances in Neural Information Processing Systems. – 2015. – Vol. 28. – P. 2503–2511."),
    ]

    for num, text in refs:
        rp = bp(doc, fi=False, sb=1, sa=1)
        rp.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        ar(rp, f"[{num}] ", bold=True, sz=12)
        ar(rp, text, sz=12)


# ─── Запуск ─────────────────────────────────────────────────────────────────

def main():
    doc = Document(DOCX_PATH)
    build_section_3_7(doc)
    doc.save(DOCX_PATH)
    n_par = len(doc.paragraphs)
    n_tbl = len(doc.tables)
    print(f"Готово. Параграфов: {n_par}, таблиц: {n_tbl}")
    print(f"Файл: {DOCX_PATH}")


if __name__ == "__main__":
    main()
