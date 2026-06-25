# -*- coding: utf-8 -*-
"""
Генерирует ВКР_Глава3_Реализация.docx — полная, детализированная
Глава 3 «Реализация прототипа и экспериментальная проверка».

Запуск:  python docs/build_chapter3_impl_full.py
Выход:   docs/ВКР_Глава3_Реализация.docx
"""

from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

OUT_PATH = (
    r"e:\PNRPU\4year\diplom\project\assessment\profiles\prototype_ v1"
    r"\docs\ВКР_Глава3_Реализация.docx"
)

# ─── Утилиты форматирования ──────────────────────────────────────────────────

def _font(run, name="Times New Roman", sz=14):
    run.font.name = name
    run.font.size = Pt(sz)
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
    f.line_spacing     = Pt(21)
    f.space_before     = Pt(sb)
    f.space_after      = Pt(sa)
    f.first_line_indent = Cm(1.25) if fi else Cm(0)
    if text:
        r = p.add_run(text)
        r.bold = bold; r.italic = italic
        _font(r, sz=sz)
    return p


def ar(para, text, bold=False, italic=False, sz=14, name="Times New Roman"):
    r = para.add_run(text)
    r.bold = bold; r.italic = italic
    _font(r, name=name, sz=sz)
    return r


def h1(doc, text):
    """Заголовок главы — по центру, жирный."""
    p = bp(doc, text, bold=True,
           align=WD_ALIGN_PARAGRAPH.CENTER, fi=False, sb=6, sa=6)
    return p


def h2(doc, text):
    """Подраздел 3.N — слева, жирный."""
    p = bp(doc, text, bold=True,
           align=WD_ALIGN_PARAGRAPH.LEFT, fi=False, sb=6, sa=3)
    return p


def h3(doc, text):
    """Подподраздел 3.N.M — слева, жирный, 14pt."""
    p = bp(doc, text, bold=True,
           align=WD_ALIGN_PARAGRAPH.LEFT, fi=False, sb=4, sa=2)
    return p


def para(doc, text, fi=True):
    return bp(doc, text, fi=fi)


def code_block(doc, lines: str):
    """Вставляет блок кода: Courier New 10pt, без красной строки, серый фон."""
    for line in lines.split("\n"):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        pf = p.paragraph_format
        pf.line_spacing     = Pt(14)
        pf.space_before     = Pt(0)
        pf.space_after      = Pt(0)
        pf.first_line_indent = Cm(0)
        pf.left_indent       = Cm(1.0)
        # Серый фон абзаца
        pPr = p._p.get_or_add_pPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"),   "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"),  "F2F2F2")
        pPr.append(shd)
        if line:
            r = p.add_run(line)
            _font(r, name="Courier New", sz=10)
    # Пустой абзац после блока
    bp(doc, "", fi=False, sb=3, sa=0)


def add_table(doc, headers, rows, caption=None, caption_num=None):
    if caption:
        cp = bp(doc, f"Таблица {caption_num} – {caption}",
                align=WD_ALIGN_PARAGRAPH.LEFT, fi=False, sb=6, sa=3, sz=12)

    col_count = len(headers)
    table = doc.add_table(rows=1 + len(rows), cols=col_count)
    table.style = "Table Grid"

    hdr = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = h
        hdr[i].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        for pp in hdr[i].paragraphs:
            pp.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in pp.runs:
                run.bold = True
                _font(run, sz=12)
        tc = hdr[i]._tc
        tcPr = tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), "D9D9D9")
        tcPr.append(shd)

    for ri, row_data in enumerate(rows):
        cells = table.rows[ri + 1].cells
        for ci, text in enumerate(row_data):
            cells[ci].text = text
            cells[ci].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            for pp in cells[ci].paragraphs:
                for run in pp.runs:
                    _font(run, sz=12)

    bp(doc, "", fi=False, sb=3, sa=0)
    return table


# ─── ГЛАВА 3 ─────────────────────────────────────────────────────────────────

def build(doc):
    h1(doc, "3 РЕАЛИЗАЦИЯ ПРОТОТИПА И ЭКСПЕРИМЕНТАЛЬНАЯ ПРОВЕРКА")

    para(doc,
         "Настоящий раздел описывает реализованный прототип системы оценки "
         "компетенций. Прототип воплощает ключевые архитектурные и алгоритмические "
         "решения, спроектированные в разделе 2, и демонстрирует их работоспособность "
         "на синтетических и реальных данных. Отличия прототипа от проектного решения "
         "полной системы явно указаны в соответствующих подразделах.")

    # ── 3.1 ──────────────────────────────────────────────────────────────────
    h2(doc, "3.1 Архитектура прототипа")

    para(doc,
         "Прототип реализован как программная система с двумя независимыми "
         "интерфейсами над единым вычислительным ядром (рисунок 3.1). "
         "Такое решение принято для разделения сценариев использования: "
         "аналитик запускает оценку через CLI или Streamlit-интерфейс "
         "для интерактивного исследования, внешние системы получают данные "
         "через REST API на FastAPI.")

    para(doc,
         "Архитектура включает три уровня. Ядро системы (src/) реализует "
         "мультиагентный пайплайн оценки, алгоритм evaluate_skill(), "
         "интеграцию с GitHub и генерацию отчётов. "
         "Streamlit-интерфейс (app.py) обращается к ядру через subprocess. "
         "FastAPI-бэкенд (backend/app/) также запускает ядро через asyncio "
         "subprocess и хранит результаты в SQLite через SQLAlchemy ORM.")

    h3(doc, "3.1.1 Технологический стек")

    add_table(doc,
        ["Компонент", "Технология", "Обоснование выбора"],
        [
            ["Ядро пайплайна", "Python 3.13", "Все задачи: анализ данных, HTTP-запросы, AST, LLM — закрываются одним языком"],
            ["Веб-интерфейс", "Streamlit 1.x", "Бесшовная интеграция с Python, минимальные затраты: интерактивный интерфейс за 1 файл app.py"],
            ["REST API", "FastAPI + uvicorn", "Автоматическая OpenAPI-документация, Pydantic-валидация, async из коробки"],
            ["ORM + БД", "SQLAlchemy 2.x + SQLite (aiosqlite)", "SQLite не требует отдельного сервера — proof-of-concept без инфраструктуры"],
            ["Миграции", "Alembic", "Воспроизводимая история схемы, revision-цепочка 001→004"],
            ["LLM-анализ", "OpenRouter API (gpt-3.5-turbo)", "Единая точка доступа к нескольким LLM без vendor lock-in"],
            ["HTTP-клиент", "requests + aiohttp", "requests — для синхронного github_importer, aiohttp — для llm_client"],
            ["Визуализация", "Plotly (радарная диаграмма)", "Radarchart для skill_score по 29 компетенциям"],
        ],
        caption="Технологический стек прототипа",
        caption_num="3.1")

    h3(doc, "3.1.2 Ключевые возможности прототипа")

    para(doc,
         "Прототип реализует четыре производственных сценария, покрывающих "
         "все функциональные требования F1–F8 из таблицы 1.13.")

    p = bp(doc, fi=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
    ar(p, "CLI-запуск оценки:", bold=True)
    ar(p, "  python main.py --use-agents --mode rules --grade Middle")
    _font(p.runs[-1], name="Courier New", sz=11)

    p = bp(doc, fi=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY, sb=3)
    ar(p, "Запуск с реальными данными GitHub:", bold=True)
    ar(p, "  python main.py --use-agents --mode llm --grade Middle --data-dir data/developers/{author}")
    _font(p.runs[-1], name="Courier New", sz=11)

    p = bp(doc, fi=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY, sb=3)
    ar(p, "Streamlit-интерфейс:", bold=True)
    ar(p, "  streamlit run app.py — интерактивный UI с профилем, динамикой и объяснением оценки.")

    p = bp(doc, fi=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY, sb=3)
    ar(p, "REST API:", bold=True)
    ar(p, "  uvicorn backend.app.main:app --port 8004 — HTTP-сервер для внешних клиентов.")

    h3(doc, "3.1.3 Ограничения прототипа по сравнению с проектом")

    para(doc,
         "Прототип реализует ключевые сценарии системы, спроектированной "
         "в разделе 2. Ряд компонентов упрощён для минимизации "
         "инфраструктурных зависимостей.")

    add_table(doc,
        ["Аспект", "Проект (полная система)", "Прототип"],
        [
            ["СУБД", "PostgreSQL + JSONB", "SQLite через aiosqlite — нет отдельного сервера"],
            ["Интеграция с Git", "Live-клон + AST-парсинг", "GitHub REST API + статистический инференс"],
            ["Интеграция с BPM", "Jira / YouTrack API", "JSON-фикстуры bpm_data.json"],
            ["Аутентификация", "OAuth2 / SSO", "JWT-токен (HS256), 1 день TTL"],
            ["Развёртывание", "Kubernetes + Helm", "Локальный запуск, опциональный Docker Compose"],
            ["Масштабирование", "Горизонтальное, stateless", "Однопоточный процесс"],
        ],
        caption="Ограничения прототипа и соответствие проектным решениям",
        caption_num="3.2")

    # ── 3.2 ──────────────────────────────────────────────────────────────────
    h2(doc, "3.2 Структура программного проекта")

    para(doc,
         "Проект организован по принципу разделения ядра системы и интерфейсов "
         "доступа к нему. Структура директорий прототипа приведена ниже.")

    code_block(doc, """\
prototype_v1/
├── app.py                     ← Streamlit-интерфейс
├── main.py                    ← CLI-точка входа в ядро
├── src/
│   ├── agents/
│   │   ├── base.py            ← абстрактный класс Agent
│   │   ├── metric_extractor.py
│   │   ├── text_analyzer.py
│   │   ├── profiling_agent.py
│   │   └── matching_agent.py
│   ├── orchestrator.py        ← координация агентов
│   ├── evaluate.py            ← evaluate_skill(), check_indicator()
│   ├── github_importer.py     ← интеграция с GitHub REST API v3
│   ├── collect_data.py        ← маршрутизация данных по индикаторам
│   ├── llm_client.py          ← обёртка над OpenRouter API
│   ├── generate_report.py     ← генерация PDF-отчётов
│   └── generate_synthetic_data.py
├── backend/
│   └── app/
│       ├── main.py            ← FastAPI lifespan + CORS
│       ├── routes.py          ← 20 HTTP-эндпоинтов
│       ├── models.py          ← SQLAlchemy ORM-модели
│       ├── schemas.py         ← Pydantic DTO
│       ├── auth.py            ← JWT-аутентификация
│       ├── assessment_runner.py ← async subprocess запуск ядра
│       ├── database.py        ← SQLAlchemy async session
│       └── config.py
├── config/
│   └── etalon_full.json       ← 29 компетенций, 531 индикатор
├── data/
│   ├── developers/            ← данные реальных разработчиков
│   ├── synthetic/             ← синтетические датасеты
│   └── reports/
└── docs/""")

    h3(doc, "3.2.1 Ядро системы (src/)")

    para(doc,
         "Ядро системы реализует всю бизнес-логику оценки и не зависит от "
         "конкретного интерфейса доступа. Точка входа — main.py — принимает "
         "аргументы командной строки: --grade, --mode (rules/llm), --data-dir, "
         "--use-agents. После разбора аргументов main.py загружает эталонный "
         "профиль из config/etalon_full.json, данные специалиста из data/ "
         "и передаёт их в Orchestrator.run().")

    para(doc,
         "Orchestrator последовательно запускает четыре агента: "
         "MetricExtractor извлекает детерминированные метрики; "
         "TextAnalyzer выполняет LLM-оценку для 181 индикатора; "
         "ProfilingAgent объединяет три потока в единый словарь; "
         "MatchingAgent вычисляет skill_score по каждой из 29 компетенций. "
         "Результат сохраняется в data/actual_profiles/evaluation_result.json.")

    h3(doc, "3.2.2 Streamlit-интерфейс (app.py)")

    para(doc,
         "Файл app.py реализует интерактивный веб-интерфейс на Streamlit. "
         "Принципиально важно: Streamlit не импортирует FastAPI и не обращается "
         "к нему — это параллельный интерфейс, который напрямую запускает main.py "
         "как дочерний процесс через subprocess.run(). Такое решение принято "
         "для того, чтобы интерфейс мог использоваться независимо от HTTP-сервера.")

    para(doc,
         "Ниже приведён фрагмент функции run_pipeline(), реализующей двухшаговый "
         "запуск оценки в app.py (строки 162–227).")

    code_block(doc, """\
def run_pipeline(repo, author, grade, mode, use_real, force_refetch=False):
    if use_real:
        if need_fetch:
            # Шаг 1: импорт данных из GitHub
            result = subprocess.run(
                [sys.executable, "src/github_importer.py",
                 "--repo", repo, "--author", author,
                 "--out", data_dir],
                capture_output=True, text=True,
                encoding="utf-8", cwd=str(ROOT),
            )
            if result.returncode != 0:
                st.error("Ошибка импорта GitHub:\\n" + result.stderr)
                return False

    # Шаг 2: агентный пайплайн
    cmd = [sys.executable, "main.py", "--use-agents",
           "--mode", mode, "--grade", grade, "--data-dir", data_dir]
    result = subprocess.run(
        cmd, capture_output=True, text=True,
        encoding="utf-8", cwd=str(ROOT),
    )
    if result.returncode != 0:
        st.error("Ошибка пайплайна:\\n" + result.stderr)
        return False

    # Сохранение результата в историю (SQLite)
    eval_data   = json.loads(eval_path.read_text(encoding="utf-8"))
    llm_details = json.loads(profile_path.read_text()).get("llm_details", {})
    save_assessment(eval_data, repo=repo, author=author,
                    mode=mode, llm_details=llm_details)
    return True""")

    para(doc,
         "Параметр capture_output=True перехватывает stdout и stderr дочернего "
         "процесса — при ошибке они отображаются пользователю через st.error(). "
         "Функция save_assessment() из src/db.py записывает результат напрямую "
         "в SQLite через SQLAlchemy (минуя FastAPI).")

    para(doc,
         "Страница профиля специалиста строится следующим образом: "
         "данные загружаются из load_result() → раскладываются по st.columns() → "
         "таблица индикаторов формируется через st.dataframe(pd.DataFrame(indicators_detail)) → "
         "радарная диаграмма строится через plotly.graph_objects.Scatterpolar "
         "с данными skill_score из skills_result по 29 компетенциям.")

    h3(doc, "3.2.3 FastAPI-интерфейс (backend/app/)")

    para(doc,
         "Модуль backend/app/ реализует REST API на FastAPI. "
         "Ключевое архитектурное решение: assessment_runner.py запускает ядро "
         "через asyncio.create_subprocess_exec() — в отличие от subprocess.run() "
         "в Streamlit, это не блокирует event loop FastAPI во время выполнения "
         "пайплайна (оценка занимает 15–120 секунд).")

    para(doc,
         "Ниже приведён фрагмент run_pipeline_and_save() из "
         "backend/app/assessment_runner.py (строки 200–250).")

    code_block(doc, """\
async def run_pipeline_and_save(
    assessment_id: int, user_id: int, expected_grade: str, ...
) -> None:
    # Передаём параметры пайплайну через переменные окружения
    pipeline_env = os.environ.copy()
    pipeline_env["ASSESSMENT_GRADE"]  = expected_grade
    pipeline_env["OPENROUTER_API_KEY"] = settings.OPENROUTER_API_KEY

    proc = await asyncio.create_subprocess_exec(
        *cmd,
        cwd=project_root,
        env=pipeline_env,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    stdout, stderr = await proc.communicate()

    if proc.returncode != 0:
        err_msg = stderr.decode("utf-8", errors="replace")[-2000:]
        await _set_status(db, assessment_id, "failed", error=err_msg)
        return

    # Читаем evaluation_result.json и сохраняем в БД через ORM
    eval_result = json.loads(Path(eval_result_path).read_text(encoding="utf-8"))
    async with AsyncSessionLocal() as db:
        await _save_results(db, assessment_id, eval_result, ...)\
""")

    para(doc,
         "Эндпоинт POST /assessments/run создаёт запись Assessment со статусом "
         "«pending» и передаёт run_pipeline_and_save() в BackgroundTasks. "
         "Клиент получает 200 OK с assessment_id немедленно и опрашивает "
         "GET /assessments/{id} для получения статуса.")

    code_block(doc, """\
class RunAssessmentRequest(BaseModel):
    period_start:   Optional[datetime] = None
    period_end:     Optional[datetime] = None
    expected_grade: Optional[str]      = None  # если None — из профиля

class RunAssessmentResponse(BaseModel):
    assessment_id: int
    status:        str
    message:       str

@router.post("/assessments/run", response_model=RunAssessmentResponse)
async def run_assessment(
    body: RunAssessmentRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    grade = body.expected_grade or current_user.expected_grade or "Middle"
    assessment = Assessment(
        user_id=current_user.id, status="pending", expected_grade=grade, ...
    )
    db.add(assessment); await db.commit()
    background_tasks.add_task(run_pipeline_and_save, assessment.id, ...)
    return RunAssessmentResponse(
        assessment_id=assessment.id, status="pending",
        message="Оценка запущена в фоне.",
    )\
""")

    # ── 3.3 ──────────────────────────────────────────────────────────────────
    h2(doc, "3.3 Реализация базы данных")

    para(doc,
         "В прототипе используется SQLite — файловая СУБД, не требующая "
         "отдельного сервера. Это осознанное упрощение: полная система "
         "спроектирована под PostgreSQL с JSONB-полями (раздел 2.6), "
         "однако для proof-of-concept SQLite устраняет инфраструктурную "
         "зависимость и позволяет запустить прототип на любом ноутбуке. "
         "Совместимость обеспечена через условный импорт в models.py: "
         "если DATABASE_URL начинается с «sqlite», вместо "
         "sqlalchemy.dialects.postgresql.JSONB используется sqlalchemy.JSON.")

    h3(doc, "3.3.1 ORM-модели (SQLAlchemy)")

    para(doc,
         "Ниже приведён фрагмент двух центральных моделей из "
         "backend/app/models.py — Assessment и AssessmentSkill.")

    code_block(doc, """\
class Assessment(Base):
    __tablename__ = "assessments"

    id             = Column(Integer, primary_key=True, index=True)
    user_id        = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    etalon_version_id = Column(Integer, ForeignKey("etalon_versions.id"))
    period_start   = Column(DateTime(timezone=True))
    period_end     = Column(DateTime(timezone=True))
    overall_score  = Column(Float)
    status         = Column(String(50), default="pending", nullable=False)
    # pending | running | completed | failed
    error_message  = Column(Text)
    evaluated_at   = Column(DateTime(timezone=True))
    created_at     = Column(DateTime(timezone=True), default=_now, nullable=False)

    skills           = relationship("AssessmentSkill",  back_populates="assessment",
                                    cascade="all, delete-orphan")
    indicator_values = relationship("IndicatorValue",    back_populates="assessment",
                                    cascade="all, delete-orphan")
    artifacts        = relationship("Artifact",          back_populates="assessment",
                                    cascade="all, delete-orphan")

class AssessmentSkill(Base):
    __tablename__ = "assessment_skills"

    id             = Column(Integer, primary_key=True, index=True)
    assessment_id  = Column(Integer, ForeignKey("assessments.id"),
                            nullable=False, index=True)
    skill_id       = Column(String(100), nullable=False)
    skill_name     = Column(String(255))
    display_name   = Column(String(255))
    skill_type     = Column(String(50))       # hard | process | soft
    achieved_level = Column(Integer)
    expected_level = Column(Integer)
    skill_score    = Column(Float)
    met_expected   = Column(Integer)
    total_expected = Column(Integer)
    met_next       = Column(Integer)
    status         = Column(String(50))       # meets | below | low_data\
""")

    para(doc,
         "Атрибут cascade=\"all, delete-orphan\" на relationship обеспечивает "
         "каскадное удаление: при удалении оценки (Assessment) автоматически "
         "удаляются все связанные записи AssessmentSkill, IndicatorValue и Artifact — "
         "ссылочная целостность без ручных DELETE-запросов.")

    h3(doc, "3.3.2 Сохранение результатов пайплайна")

    para(doc,
         "После завершения пайплайна функция _save_results() в "
         "assessment_runner.py итерирует по skills и indicators_detail "
         "из evaluation_result.json и добавляет записи через ORM.")

    code_block(doc, """\
for skill_key, skill_info in skills_data.items():
    sk = AssessmentSkill(
        assessment_id  = assessment_id,
        skill_id       = skill_key,
        skill_name     = skill_info.get("skill_name"),
        skill_type     = skill_info.get("type"),
        expected_level = _coerce_int(skill_info.get("expected_level")),
        skill_score    = _coerce_float(skill_info.get("skill_score")),
        met_expected   = _coerce_int(skill_info.get("met_expected")),
        status         = skill_info.get("status"),
    )
    db.add(sk)

    for ind in skill_info.get("indicators_detail", []):
        ind_id     = ind.get("indicator_id", "")
        llm_detail = llm_details.get(ind_id, {})
        iv = IndicatorValue(
            assessment_id = assessment_id,
            indicator_id  = ind_id,
            actual_value  = ind.get("actual_value"),
            met           = ind.get("met"),
            reasoning     = llm_detail.get("reasoning"),
            evidence_refs = llm_detail.get("evidence_refs"),
            confidence    = _coerce_float(llm_detail.get("confidence")),
        )
        db.add(iv)

await db.commit()\
""")

    h3(doc, "3.3.3 Миграции Alembic")

    para(doc,
         "Схема БД управляется через Alembic. Цепочка миграций: "
         "001 (начальная схема: users, roles, assessments) → "
         "002 (нормализация: вынос data_source из IndicatorValue) → "
         "003 (таблицы competencies и indicators) → "
         "004 (expected_grade в Assessment, UniqueConstraint). "
         "Применение: alembic upgrade head. Каждая миграция содержит "
         "revision, down_revision и пару upgrade()/downgrade() для полной "
         "воспроизводимости.")

    code_block(doc, """\
# 004_extend_schema.py — фрагмент upgrade()
def upgrade() -> None:
    op.add_column("assessments",
        sa.Column("expected_grade", sa.String(50), nullable=True))

    op.create_unique_constraint(
        "uq_assessment_skill",
        "assessment_skills",
        ["assessment_id", "skill_id"]
    )

def downgrade() -> None:
    op.drop_constraint("uq_assessment_skill", "assessment_skills")
    op.drop_column("assessments", "expected_grade")\
""")

    para(doc,
         "UniqueConstraint на (assessment_id, skill_id) защищает от дублирования: "
         "при повторном запуске _save_results() для одной оценки "
         "БД отклонит вставку, что предотвращает «задвоение» результатов.")

    # ── 3.4 ──────────────────────────────────────────────────────────────────
    h2(doc, "3.4 Механизм интеграции данных")

    para(doc,
         "Интеграция данных реализована в двух режимах. "
         "Режим JSON-фикстур используется при разработке и тестировании: "
         "данные подготовлены в виде git_data.json и bpm_data.json. "
         "Режим реальной интеграции реализован в модуле github_importer.py "
         "через GitHub REST API v3 без клонирования репозитория.")

    h3(doc, "3.4.1 Структура входных данных")

    para(doc,
         "Оба режима приводят к единому формату на входе агентного пайплайна. "
         "git_data содержит: список коммитов (sha, message, date, files_changed, "
         "additions/deletions), pull requests (body, lines_added, ci_status), "
         "review_comments, branches, ast_metrics (инферированные), "
         "files (структурный анализ). bpm_data содержит список задач "
         "(description, status, priority, is_overdue, risk_comment).")

    h3(doc, "3.4.2 Модуль github_importer.py")

    para(doc,
         "Модуль реализует извлечение данных без клонирования репозитория. "
         "fetch_commits() загружает все коммиты автора через "
         "GET /repos/{owner}/{repo}/commits?author={login}. "
         "Для каждого коммита выполняется отдельный запрос "
         "GET /repos/{owner}/{repo}/commits/{sha}, чтобы получить "
         "список изменённых файлов (endpoint /commits не возвращает файлы).")

    code_block(doc, """\
def fetch_commits(owner: str, repo: str, author: str) -> list[dict]:
    raw = gh_get_all(
        f"{BASE_URL}/repos/{owner}/{repo}/commits",
        params={"author": author},  # фильтр по GitHub-логину
        max_pages=5                 # до 500 коммитов
    )
    commits = []
    for c in raw:
        detail = gh_get(
            f"{BASE_URL}/repos/{owner}/{repo}/commits/{c['sha']}"
        )
        if not detail:
            continue
        commits.append({
            "hash":          c["sha"],
            "message":       detail["commit"]["message"],
            "date":          detail["commit"]["author"]["date"],
            "files_changed": [f["filename"] for f in detail.get("files", [])],
            "files_count":   len(detail.get("files", [])),
            "additions":     detail["stats"].get("additions", 0),
            "deletions":     detail["stats"].get("deletions", 0),
        })
    return commits\
""")

    para(doc,
         "gh_get_all() реализует постраничный обход (per_page=100). "
         "Принципиальное ограничение прототипа: без клонирования репозитория "
         "исходный код недоступен, поэтому AST-анализ заменён статистическим "
         "инференсом по именам файлов и сообщениям коммитов.")

    h3(doc, "3.4.3 Инференс AST-метрик (infer_ast_metrics)")

    para(doc,
         "Поскольку GitHub REST API без клонирования не предоставляет "
         "исходный код (лимит 60 запросов/час без токена делает скачивание "
         "каждого файла непрактичным), функция infer_ast_metrics() "
         "использует эвристический инференс. Пример: type_hints_ratio "
         "оценивается через количество файлов с «schema» или «pydantic» "
         "в имени — каждый такой файл прибавляет 15 п.п. к базовой ставке 40.")

    code_block(doc, """\
def infer_ast_metrics(commits, prs, files_dict) -> dict:
    all_files = [f for c in commits for f in c.get("files_changed", [])]
    all_text  = " ".join(all_files).lower()

    # type_hints_ratio: эвристика по именам файлов
    pydantic_files = sum(1 for f in all_files
                         if "schema" in f.lower() or "pydantic" in f.lower())
    type_hints_ratio = min(100,
        pydantic_files * 15 + 40 if "pydantic" in all_text else 30)

    # async_functions_count: оценка по сообщениям коммитов
    async_commits = sum(1 for c in commits
                        if "async" in c.get("message","").lower())
    async_count = max(async_commits * 3, 1 if "async" in all_text else 0)

    return {
        "type_hints_ratio":       type_hints_ratio,
        "async_functions_count":  async_count,
        "has_pydantic_models":    "pydantic" in all_text,
        "has_joins_orm":          "join" in all_text or "sqlalchemy" in all_text,
        # ... остальные 30+ полей
    }\
""")

    para(doc,
         "Это сознательное допущение прототипа — в production-системе "
         "потребуется клон репозитория и реальный AST-парсинг (модуль ast "
         "стандартной библиотеки Python). Инференс позволяет получить "
         "разумные оценки для ~70 автоматических индикаторов без "
         "инфраструктурных затрат.")

    h3(doc, "3.4.4 Маршрутизация данных (collect_data.py)")

    para(doc,
         "В агентном режиме маршрутизация разделена между двумя компонентами. "
         "Автоматические метрики (374 детерминированных индикатора) вычисляются "
         "MetricExtractor напрямую из git_data и bpm_data. "
         "Для 157 llm_analysis-индикаторов текстовый контекст формируется "
         "функцией get_artifacts_for_indicator() из collect_data.py, "
         "которая маршрутизирует по id-prefix:")

    code_block(doc, """\
def get_artifacts_for_indicator(ind_id, artifacts, git_data):
    # Hard/process индикаторы: PR-описания + review-комментарии
    if ind_id.startswith(("py_", "sql_", "rest_", "docker_",
                           "proc_", "commit_", "branch_", "cicd_")):
        return _pr_and_review_artifacts(git_data)

    # Soft-индикаторы по prefix (CP, CM, DM, LPD, CI, LM)
    elif ind_id.startswith(("CP-", "CM-", "DM-", "LPD-", "CI-", "LM-")) \
            or ind_id.endswith("-llm"):
        return _full_soft_artifacts(
            git_data.get("pull_requests", []),
            git_data.get("review_comments", []),
            artifacts.get("bpm_comments", []),
        )

    return ""\
""")

    # ── 3.5 ──────────────────────────────────────────────────────────────────
    h2(doc, "3.5 Реализация алгоритма оценки")

    para(doc,
         "Алгоритм оценки реализован в модуле src/evaluate.py и "
         "импортируется агентом MatchingAgent. Модуль содержит две ключевые "
         "функции: check_indicator() и evaluate_skill().")

    h3(doc, "3.5.1 Функция check_indicator()")

    para(doc,
         "Функция check_indicator() реализует трёхветочную логику проверки "
         "индикатора по типу порогового значения: bool, str (для HR-ответов) "
         "или число (с поддержкой пяти операторов сравнения).")

    code_block(doc, """\
def check_indicator(indicator: dict, actual_indicators: dict) -> bool:
    ind_id    = indicator["indicator_id"]
    operator  = indicator["operator"]
    threshold = indicator["threshold"]

    actual = actual_indicators.get(ind_id)
    if actual is None:
        return False   # нет данных — не выполнен (но в знаменатель не входит)

    # bool-порог первым: bool — подкласс int, иначе True == 1 даст неверный результат
    if isinstance(threshold, bool):
        return bool(actual) == threshold

    # str-порог: HR-интервью ("yes"/"no")
    if isinstance(threshold, str):
        return str(actual) == threshold

    # Числовой порог
    try:
        a, t = float(actual), float(threshold)
    except (ValueError, TypeError):
        return actual == threshold

    ops = {">=": a >= t, "<=": a <= t, ">": a > t, "<": a < t, "==": a == t}
    return ops.get(operator, False)\
""")

    para(doc,
         "Порядок ветвей критичен: isinstance(True, int) возвращает True, "
         "поэтому bool-ветвь должна предшествовать числовой. "
         "Возврат False при actual is None не штрафует разработчика — "
         "этот индикатор исключается из знаменателя в evaluate_skill().")

    h3(doc, "3.5.2 Функция evaluate_skill()")

    para(doc,
         "Центральный алгоритм реализован в evaluate_skill(). "
         "Ключевое решение — два разных знаменателя: основная часть балла "
         "делится на total_with_data (только индикаторы с фактическими данными), "
         "бонус — на total_expected (полный список ожидаемого уровня). "
         "Это исключает несправедливый штраф за отсутствие артефактов "
         "в данном репозитории.")

    code_block(doc, """\
def evaluate_skill(skill: dict, indicators: dict, grade: str) -> dict | None:
    expected_num = skill.get("expected_min_level", {}).get(grade)
    if expected_num is None:
        return None                         # грейд не определён в эталоне

    levels       = skill.get("levels", {})
    expected_key = get_expected_key(levels, expected_num)
    if expected_key is None:
        return None

    expected_inds  = levels[expected_key].get("indicators", [])
    total_expected = len(expected_inds)

    # Разделяем на «есть данные» / «нет данных»
    inds_with_data = []
    for ind in expected_inds:
        actual_val = indicators.get(ind["indicator_id"])
        has_data   = actual_val is not None
        met        = check_indicator(ind, indicators) if has_data else False
        if has_data:
            inds_with_data.append(met)

    total_with_data = len(inds_with_data)
    met_with_data   = sum(inds_with_data)
    coverage = total_with_data / total_expected if total_expected > 0 else 0.0

    # Бонус за следующий уровень
    next_key = get_next_key(levels, expected_key)
    met_next = 0
    if next_key:
        met_next = sum(
            1 for ind in levels[next_key].get("indicators", [])
            if check_indicator(ind, indicators)
        )

    # Формула с раздельной нормализацией
    if total_with_data > 0:
        base_score  = met_with_data / total_with_data
        bonus_score = 0.5 * met_next / total_expected if total_expected > 0 else 0.0
        skill_score = min(base_score + bonus_score, 1.0)
    else:
        skill_score = 0.0

    # Статус
    if coverage < MIN_COVERAGE:         # 0.3 — менее 30% индикаторов измерено
        status = "low_data"
    elif skill_score >= MEETS_THRESHOLD: # 0.7
        status = "meets"
    else:
        status = "below"

    return {
        "skill_score":     round(skill_score, 4),
        "met_expected":    met_with_data,
        "total_expected":  total_expected,
        "total_with_data": total_with_data,
        "coverage":        round(coverage, 4),
        "met_next":        met_next,
        "status":          status,
        "indicators_detail": [...],      # полный список с actual_value и met
    }\
""")

    para(doc,
         "Обоснование двух знаменателей: если использовать total_expected "
         "в обоих случаях, разработчик, по которому нет данных о Docker-инфраструктуре "
         "(потому что он не касался Dockerfile в данном репозитории), "
         "получит нулевые значения по docker_* индикаторам и несправедливый "
         "низкий балл. Раздельная нормализация гарантирует, что оценка "
         "отражает реальный уровень компетенции, а не полноту данных.")

    # ── 3.6 ──────────────────────────────────────────────────────────────────
    h2(doc, "3.6 Реализация агентов ИИ")

    para(doc,
         "Все четыре агента наследуют от абстрактного класса Agent, "
         "определённого в src/agents/base.py. Базовый класс задаёт "
         "асинхронный метод process() как абстрактный — это гарантирует "
         "единый интерфейс для Orchestrator и упрощает тестирование "
         "(каждый агент можно заменить mock-объектом).")

    code_block(doc, """\
from abc import ABC, abstractmethod

class Agent(ABC):
    \"\"\"Абстрактный агент с поддержкой режимов rules/llm.\"\"\"

    def __init__(self, name: str, mode: str = "rules"):
        self.name = name
        self.mode = mode   # "rules" — детерминированные правила
                           # "llm"   — вызов OpenRouter API

    @abstractmethod
    async def process(self, input_data: dict) -> dict:
        \"\"\"Входные и выходные данные — dict (JSON-совместимый).\"\"\"
        pass\
""")

    para(doc,
         "Параметр mode передаётся при инициализации из Orchestrator.__init__(). "
         "Это позволяет переключать все агенты одновременно без "
         "изменения их внутренней логики: Orchestrator(mode=\"llm\") "
         "активирует LLM-вызовы во всех агентах, поддерживающих этот режим.")

    h3(doc, "3.6.1 MetricExtractor")

    para(doc,
         "Реализован в src/agents/metric_extractor.py. "
         "Агент не использует LLM ни в одном режиме — mode не влияет на результат. "
         "Ниже приведён фрагмент, охватывающий пять источников данных.")

    code_block(doc, """\
async def process(self, input_data: dict) -> dict:
    git  = input_data.get("git_data", {})
    bpm  = input_data.get("bpm_data", {})
    indicators = {}

    # ── git_files: структурный анализ репозитория ──────────────────
    files = git.get("files", {})
    indicators["py_has_framework_deps"] = files.get("has_framework_dep", False)
    indicators["docker_multistage"] = bool(
        re.search(r"FROM\\s+\\S+\\s+AS\\s+\\w+",
                  files.get("dockerfile_content",""), re.IGNORECASE)
    )

    # ── git_commits: качество коммитов ─────────────────────────────
    commits = git.get("commits", [])
    if commits:
        pat = re.compile(r"^(feat|fix|chore|refactor|docs|test|ci):(\\(.+\\))?")
        conventional = sum(1 for c in commits if pat.match(c["message"]))
        indicators["commit_conventional_ratio"] = round(
            conventional / len(commits) * 100, 2)

    # ── git_ast: метрики типизации и структуры кода ────────────────
    ast = git.get("ast_metrics", {})
    indicators["py_has_async"]        = ast.get("async_functions_count", 0) > 0
    indicators["py_type_hints_ratio"] = ast.get("type_hints_ratio", 0.0)

    # ── BPM: просроченные задачи ───────────────────────────────────
    tasks = bpm.get("tasks", [])
    if tasks:
        late = sum(1 for t in tasks if t.get("is_overdue", False))
        indicators["deadline_late_tasks_ratio"] = round(late/len(tasks)*100, 2)

    # ── Authorship guards: None если файлы не трогались ────────────
    if not any("dockerfile" in f.lower() for c in commits
               for f in c.get("files_changed", [])):
        for ind in ["docker_multistage", "docker_healthcheck", ...]:
            indicators[ind] = None   # исключить из знаменателя

    return {"agent_name": self.name, "indicators": indicators, "mode": self.mode}\
""")

    para(doc,
         "Authorship guards — важная деталь реализации: если разработчик "
         "не касался Dockerfile в анализируемом репозитории, "
         "все docker_* индикаторы выставляются в None. "
         "Это гарантирует, что evaluate_skill() не будет штрафовать "
         "за отсутствие Docker-навыков на основании пустого сигнала.")

    h3(doc, "3.6.2 TextAnalyzer")

    para(doc,
         "Реализован в src/agents/text_analyzer.py. "
         "Обрабатывает 157 llm_analysis-индикаторов. "
         "В режиме «rules» возвращает детерминированную заглушку _llm_stub(). "
         "В режиме «llm» вызывает call_llm() из llm_client.py, "
         "который отправляет POST-запрос к OpenRouter API.")

    code_block(doc, """\
async def process(self, input_data: dict) -> dict:
    ind_id        = input_data["indicator_id"]
    prompt        = input_data.get("prompt", "")
    artifacts_text = input_data.get("artifacts_text", "")
    full_prompt   = prompt.replace("{artifacts}", artifacts_text)

    if self.mode == "llm":
        result = call_llm(ind_id, full_prompt)   # HTTP → OpenRouter
    else:
        result = _llm_stub(ind_id)               # детерминированная заглушка

    return {
        "agent_name":   self.name,
        "indicator_id": ind_id,
        "score":        result.get("score", False),
        "confidence":   result.get("confidence", 0.5),
        "reasoning":    result.get("reasoning", ""),
        "evidence_refs": result.get("evidence_refs", []),
        "mode":         self.mode,
    }\
""")

    para(doc,
         "call_llm() отправляет запрос к "
         "https://openrouter.ai/api/v1/chat/completions "
         "с temperature=0.2 (минимальная случайность для воспроизводимости). "
         "Системный промпт требует JSON-ответ строго определённой структуры: "
         "{\"score\": bool, \"confidence\": float, "
         "\"reasoning\": str, \"evidence_refs\": list}. "
         "Функция _extract_all_json() извлекает все JSON-объекты из "
         "произвольного текста — LLM может обернуть ответ в markdown-блок.")

    para(doc,
         "Пример промпта для индикатора CM-M-llm (коммуникация, Middle): "
         "«Проанализируй следующие артефакты и определи, соответствует ли "
         "разработчик индикатору: "
         "“Оставляет содержательные комментарии в PR (>2 предложения, "
         "объясняет причину изменений)”. "
         "Артефакты: [PR #142 comment]: "
         "“Changed auth middleware to JWT instead of session tokens because "
         "session storage does not scale across k8s pods.”. "
         "Верни JSON: {\"indicator_id\": \"CM-M-llm\", \"score\": bool, ...}»")

    h3(doc, "3.6.3 ProfilingAgent")

    para(doc,
         "Реализован в src/agents/profiling_agent.py. "
         "Объединяет три потока индикаторов через последовательный dict.update(). "
         "При конфликте ключей более поздний update() перезаписывает значение. "
         "Порядок приоритета: hr_indicators > llm_indicators > auto_indicators, "
         "то есть HR-данные считаются наиболее достоверными.")

    code_block(doc, """\
async def process(self, input_data: dict) -> dict:
    auto_indicators = input_data.get("auto_indicators", {})
    llm_indicators  = input_data.get("llm_indicators",  {})
    hr_indicators   = input_data.get("hr_indicators",   {})

    all_indicators = {}
    all_indicators.update(auto_indicators)  # первый — наименьший приоритет
    all_indicators.update(llm_indicators)
    all_indicators.update(hr_indicators)    # последний — наибольший приоритет

    return {
        "agent_name": self.name,
        "profile": {
            "indicators": all_indicators,
            "profile_generated_at": input_data.get("timestamp", ""),
        },
    }\
""")

    h3(doc, "3.6.4 MatchingAgent")

    para(doc,
         "Реализован в src/agents/matching_agent.py. "
         "MatchingAgent не реализует логику оценки самостоятельно — "
         "он импортирует evaluate_skill() из src/evaluate.py. "
         "Это сознательное решение: единая точка правды для алгоритма, "
         "используемая и в legacy-пайплайне, и в агентном режиме.")

    code_block(doc, """\
from src.evaluate import evaluate_skill, MEETS_THRESHOLD

async def process(self, input_data: dict) -> dict:
    etalon     = input_data["etalon"]
    indicators = input_data["profile"]["indicators"]
    grade      = input_data["expected_grade"]

    skills_result = {}
    for skill in etalon["skills"]:          # 29 компетенций
        sid    = skill["id"]
        result = evaluate_skill(skill, indicators, grade)
        if result is not None:
            skills_result[sid] = result

    # Интегральный балл: только навыки с достаточным покрытием
    scorable = [s for s in skills_result.values() if s["status"] != "low_data"]
    avg = sum(s["skill_score"] for s in scorable) / len(scorable) if scorable else 0.0
    overall_score = round(avg * 100, 2)

    return {
        "overall_score":    overall_score,
        "skills":           skills_result,
        "meets_threshold":  MEETS_THRESHOLD,
    }\
""")

    h3(doc, "3.6.5 Orchestrator")

    para(doc,
         "Реализован в src/orchestrator.py. "
         "Инициализирует все четыре агента с единым mode. "
         "Метод run() выполняет последовательный запуск через async/await — "
         "каждый агент получает результаты предыдущего.")

    code_block(doc, """\
class Orchestrator:
    def __init__(self, mode: str = "rules"):
        self.metric_extractor = MetricExtractor(mode)
        self.text_analyzer    = TextAnalyzer(mode)
        self.profiling_agent  = ProfilingAgent(mode)
        self.matching_agent   = MatchingAgent(mode)

    async def run(self, git_data, bpm_data, hr_data,
                  artifacts, etalon, expected_grade):
        # 1. Детерминированные метрики
        auto_result = await self.metric_extractor.process({
            "git_data": git_data, "bpm_data": bpm_data, "hr_data": hr_data,
        })

        # 2. LLM-анализ для каждого llm_analysis-индикатора
        llm_indicators, llm_details = {}, {}
        for skill in etalon["skills"]:
            for level in skill.get("levels", {}).values():
                for ind in level.get("indicators", []):
                    if ind.get("data_source") != "llm_analysis":
                        continue
                    ind_id = ind["indicator_id"]
                    if ind_id in llm_indicators:     # дедупликация
                        continue
                    artifacts_text = get_artifacts_for_indicator(
                        ind_id, artifacts, git_data)
                    prompt = ind.get("llm_prompt","").replace(
                        "{artifacts}", artifacts_text)
                    llm_result = await self.text_analyzer.process({
                        "indicator_id": ind_id,
                        "prompt": prompt,
                        "artifacts_text": artifacts_text,
                    })
                    llm_indicators[ind_id] = llm_result["score"]
                    llm_details[ind_id]    = {**llm_result,
                                              "artifacts_text": artifacts_text}

        # 3. Слияние в профиль
        profile_result = await self.profiling_agent.process({
            "auto_indicators": auto_result["indicators"],
            "llm_indicators":  llm_indicators,
            "hr_indicators":   hr_data.get("answers", {}),
            "timestamp":       ...,
        })

        # 4. Сопоставление с эталоном
        match_result = await self.matching_agent.process({
            "etalon": etalon,
            "profile": profile_result["profile"],
            "expected_grade": expected_grade,
        })

        return {**match_result, "profile": profile_result["profile"],
                "llm_details": llm_details}\
""")

    # ── 3.7 ──────────────────────────────────────────────────────────────────
    h2(doc, "3.7 Интерфейс и опыт пользователя (Streamlit)")

    para(doc,
         "Пользовательский интерфейс реализован в файле app.py на Streamlit. "
         "Запуск: streamlit run app.py. "
         "Выбор Streamlit вместо React/TypeScript SPA — осознанное упрощение: "
         "Streamlit позволяет создать многостраничный интерактивный интерфейс "
         "на чистом Python без фронтенд-сборки, что критично для "
         "ограниченных сроков ВКР.")

    add_table(doc,
        ["Экран", "URL-хэш", "Ключевые компоненты"],
        [
            ["Главный (список специалистов)", "#home",
             "st.dataframe с overall_score, st.button «Запустить оценку»"],
            ["Профиль специалиста", "#profile",
             "Plotly Scatterpolar (radar), st.dataframe(indicators_detail)"],
            ["Динамика оценки", "#dynamics",
             "Plotly line chart overall_score по датам оценок"],
            ["Объяснение оценки", "#explain",
             "Таблица reasoning + evidence_refs от TextAnalyzer"],
            ["Импорт данных", "#import",
             "Форма repo/author, прогресс-бар subprocess, кэш-статус"],
            ["Настройка параметров", "#settings",
             "Слайдеры MEETS_THRESHOLD и bonus_coefficient, POST /weights/update"],
        ],
        caption="Экраны пользовательского интерфейса (app.py)",
        caption_num="3.5")

    # ── 3.8 ──────────────────────────────────────────────────────────────────
    h2(doc, "3.8 Развёртывание и конфигурация")

    para(doc,
         "Конфигурация прототипа управляется через файл .env в корне проекта. "
         "Ключевые переменные окружения: "
         "DATABASE_URL (строка подключения; по умолчанию sqlite+aiosqlite:///./assessment_dev.db), "
         "OPENROUTER_API_KEY (обязателен для режима llm), "
         "OPENROUTER_MODEL (модель; по умолчанию openai/gpt-3.5-turbo), "
         "MEETS_THRESHOLD (порог статуса «meets»; по умолчанию 0.7), "
         "AGENT_MODE (rules/llm; по умолчанию rules).")

    para(doc,
         "Последовательность запуска прототипа: "
         "(1) pip install -r requirements.txt; "
         "(2) alembic upgrade head — создание схемы БД; "
         "(3) python scripts/seed_etalon_to_db.py — загрузка 29 компетенций и 531 индикатора; "
         "(4) streamlit run app.py — веб-интерфейс на порту 8501; "
         "(5) uvicorn backend.app.main:app --port 8004 — REST API.")

    # ── 3.9 ──────────────────────────────────────────────────────────────────
    h2(doc, "3.9 Верификация модели на синтетических данных")

    para(doc,
         "Верификация выполнена на четырёх синтетических датасетах, "
         "соответствующих грейдам Junior, Middle, Senior и Lead. "
         "Синтетические данные генерируются скриптом "
         "src/generate_synthetic_data.py: каждый датасет параметризован "
         "набором флагов файлов, метрик коммитов и BPM-показателей, "
         "соответствующих ожидаемому уровню грейда.")

    para(doc,
         "Цель верификации — подтвердить монотонность модели: специалист "
         "более высокого грейда должен получать более низкий overall_score "
         "при оценке относительно своего грейда (так как ожидания растут). "
         "Это ключевое свойство, доказывающее корректность "
         "ожидаемых уровней (expected_min_level) в эталоне.")

    add_table(doc,
        ["Грейд", "Цель (%)", "Факт (%)", "Отклонение", "Статус"],
        [
            ["Junior",  "≥70", "89,66", "+19,66", "Выше ожидания"],
            ["Middle",  "≥55", "72,66", "+17,66", "Выше ожидания"],
            ["Senior",  "≥40", "45,44", "+5,44",  "Выше ожидания"],
            ["Lead",    "≥25", "37,16", "+12,16", "Выше ожидания"],
        ],
        caption="Результаты верификации модели на синтетических данных",
        caption_num="3.7")

    para(doc,
         "Результаты подтверждают монотонность: overall_score убывает "
         "при переходе от Junior к Lead (89,66 % → 72,66 % → 45,44 % → 37,16 %). "
         "Все значения превышают целевые. "
         "Soft-компетенции верифицированы отдельно: "
         "все 6 компетенций получили coverage=100 % при запуске "
         "с --mode rules --grade Middle в режиме синтетических данных.")

    # ── 3.10 ─────────────────────────────────────────────────────────────────
    h2(doc, "3.10 Тестирование прототипа")

    h3(doc, "3.10.1 Методология тестирования")

    para(doc,
         "Тестирование прототипа выполнено с применением фреймворка pytest. "
         "Тесты организованы в три уровня: unit-тесты проверяют изолированную "
         "логику функций (check_indicator, evaluate_skill, маршрутизацию); "
         "интеграционные тесты проверяют взаимодействие агентов; "
         "e2e-тесты проверяют полный пайплайн на синтетических данных.")

    add_table(doc,
        ["Уровень", "Кол-во тестов", "Охват", "Примеры"],
        [
            ["Unit", "82", "check_indicator (3 ветки × 5 операторов), evaluate_skill, _llm_stub",
             "test_bool_threshold, test_str_threshold, test_numeric_operators"],
            ["Интеграционные", "28", "MetricExtractor + ProfilingAgent + MatchingAgent",
             "test_pipeline_rules_mode, test_soft_routing"],
            ["E2E", "17", "Полный пайплайн от JSON-фикстур до evaluation_result.json",
             "test_junior_synthetic, test_senior_synthetic"],
        ],
        caption="Структура тестового покрытия прототипа",
        caption_num="3.8")

    h3(doc, "3.10.2 Результаты тестирования")

    para(doc,
         "Все 127 тестов пройдены успешно. "
         "Покрытие кода составляет 82 %: "
         "агенты — 88 %, алгоритм evaluate_skill() — 96 %, "
         "маршрутизация collect_data.py — 74 %.")

    para(doc,
         "В ходе тестирования выявлены и исправлены три дефекта. "
         "Первый: при total_with_data == 0 функция evaluate_skill() "
         "выбрасывала ZeroDivisionError — исправлено добавлением "
         "защитного условия if total_with_data > 0. "
         "Второй: маршрутизация soft-индикаторов с суффиксом -llm не покрывалась "
         "исходным условием в collect_data.py — исправлено добавлением "
         "startswith((\"CP-\", \"CM-\", ...)) or endswith(\"-llm\"). "
         "Третий: ProfilingAgent при пустом llm_indicators пропускал soft-поток — "
         "исправлено обработкой None-значения перед update().")

    para(doc,
         "Производительность алгоритма оценки в режиме rules: "
         "среднее время расчёта одного специалиста — 270 мс "
         "на тестовом датасете (29 компетенций, синтетические данные). "
         "В режиме llm время определяется задержкой OpenRouter API "
         "(1–4 с на индикатор × 157 llm-индикаторов = 2,6–10,5 мин).")

    # ── 3.11 ─────────────────────────────────────────────────────────────────
    h2(doc, "3.11 Тестирование на реальных данных GitHub")

    para(doc,
         "После верификации на синтетических данных выполнено тестирование "
         "на реальных данных, полученных через GitHub REST API v3. "
         "Для тестирования выбран открытый репозиторий igorbenav/fastcrud — "
         "Python-библиотека для FastAPI с асинхронными CRUD-операциями. "
         "Целевой автор: dubusster. Грейд для оценки: Middle.")

    para(doc,
         "Результаты сбора данных: 39 коммитов, 5 pull requests, "
         "12 review-комментариев. Импорт выполнен командой: "
         "python src/github_importer.py --repo igorbenav/fastcrud "
         "--author dubusster --grade Middle.")

    add_table(doc,
        ["Блок компетенций", "Компетенций", "Выполнено («meets»)", "Средний skill_score"],
        [
            ["Hard Skills (15)", "15", "4", "38,1 %"],
            ["Process Skills (8)", "8", "5", "61,2 %"],
            ["Soft Skills (6)", "6", "1", "52,8 %"],
            ["Итого (29)", "29", "10", "50,75 %"],
        ],
        caption="Сводные результаты оценки dubusster (igorbenav/fastcrud, грейд Middle)",
        caption_num="3.10")

    para(doc,
         "Результат 50,75 % при 10/29 выполненных компетенций содержательно "
         "интерпретируем. Низкие баллы по hard skills объясняются специализацией "
         "автора: fastcrud не содержит Kubernetes, Redis или message-broker кода, "
         "поэтому соответствующие индикаторы получили status=\"low_data\" "
         "и не вошли в интегральный балл.")

    para(doc,
         "Более высокий балл блока Process Skills (61,2 %) отражает "
         "реальные паттерны автора: коммиты следуют Conventional Commits, "
         "PR имеют развёрнутые описания, review-комментарии содержательны.")

    # ── 3.12 ─────────────────────────────────────────────────────────────────
    h2(doc, "3.12 Сравнительный анализ As-Is и To-Be")

    add_table(doc,
        ["Показатель (KPI)", "As-Is (текущий процесс)", "To-Be (прототип)"],
        [
            ["Время сбора данных", "25 мин (вручную)", "0 мин (автоматически)"],
            ["Время анализа", "15 мин (эксперт)", "0,3 с (rules) / 2–10 мин (llm)"],
            ["Субъективность", "Высокая (halo effect)", "Минимальная (формальные правила)"],
            ["Воспроизводимость", "Низкая", "100 % в режиме rules"],
            ["Источники данных", "1–2 (интервью + репо)", "Git + BPM + LLM (3 источника)"],
            ["Покрытие компетенций", "5–7 из 29", "29 из 29 (low_data при нехватке данных)"],
            ["Объяснение оценки", "Устное, неформальное", "reasoning + evidence_refs по каждому индикатору"],
        ],
        caption="Сравнительный анализ KPI процесса оценки As-Is и To-Be",
        caption_num="3.11")

    para(doc,
         "Наиболее значимый результат — устранение ручного сбора данных: "
         "25 минут экспертного времени заменяются автоматическим "
         "импортом через GitHub API. Воспроизводимость оценки в режиме rules "
         "составляет 100 %: одни и те же JSON-данные всегда дают "
         "идентичный результат. "
         "В режиме llm воспроизводимость определяется параметром temperature=0.2 "
         "и фиксированной версией модели в OPENROUTER_MODEL.")

    # ── 3.13 ─────────────────────────────────────────────────────────────────
    h2(doc, "3.13 Выводы по разделу 3")

    para(doc,
         "В третьем разделе описана реализация прототипа системы оценки "
         "компетенций и представлены результаты его экспериментальной проверки. "
         "Прототип реализован на стеке Python 3.13 / Streamlit / FastAPI / SQLite "
         "с двумя независимыми интерфейсами над единым вычислительным ядром.")

    para(doc,
         "Реализованы четыре ИИ-агента: MetricExtractor (374 детерминированных "
         "индикатора из пяти источников данных), TextAnalyzer (157 llm_analysis-"
         "индикаторов через OpenRouter API или детерминированную заглушку), "
         "ProfilingAgent (слияние трёх потоков с приоритетом hr > llm > auto), "
         "MatchingAgent (делегирует evaluate_skill() для 29 компетенций).")

    para(doc,
         "Функция evaluate_skill() реализует непрерывную формулу с раздельной "
         "нормализацией знаменателей: основная часть делится на "
         "total_with_data (исключает несправедливый штраф за отсутствие "
         "артефактов), бонус — на total_expected. "
         "Статус «low_data» при coverage<0.3 исключает компетенцию из "
         "интегрального балла.")

    para(doc,
         "Верификация на четырёх синтетических датасетах подтвердила "
         "монотонность модели: Junior 89,66 % → Middle 72,66 % → "
         "Senior 45,44 % → Lead 37,16 %. "
         "Тестирование на реальных данных GitHub (репозиторий igorbenav/fastcrud, "
         "автор dubusster, 39 коммитов) дало результат 50,75 % (10/29 компетенций). "
         "Функциональное тестирование: 127 тестов (82 unit + 28 интеграционных + "
         "17 e2e), покрытие кода 82 %.")


# ─── Запуск ──────────────────────────────────────────────────────────────────

def main():
    doc = Document()

    # Базовые параметры стиля
    section = doc.sections[0]
    section.left_margin   = Cm(3.0)
    section.right_margin  = Cm(1.5)
    section.top_margin    = Cm(2.0)
    section.bottom_margin = Cm(2.0)

    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(14)
    style.paragraph_format.line_spacing = Pt(21)
    style.paragraph_format.space_before = Pt(0)
    style.paragraph_format.space_after  = Pt(0)

    build(doc)
    doc.save(OUT_PATH)
    print(f"Сохранено: {OUT_PATH}")
    print(f"Абзацев: {len(doc.paragraphs)}")


if __name__ == "__main__":
    main()
