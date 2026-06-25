# -*- coding: utf-8 -*-
"""
app.py — Streamlit-интерфейс системы оценки компетенций.

Запуск:
    streamlit run app.py
"""

import json
import subprocess
import sys
import threading
import time
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from dotenv import load_dotenv

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT))
load_dotenv(ROOT / ".env")

from src.db import init_db, save_assessment, get_all_assessments, get_authors, get_history_for_author

init_db()

# ── Хранилище активных процессов (module-level, переживает reruns Streamlit) ──
_active_procs: dict[int, subprocess.Popen] = {}
_active_lock   = threading.Lock()


def _register_proc(pid: int, proc: subprocess.Popen) -> None:
    with _active_lock:
        _active_procs[pid] = proc


def _unregister_proc(pid: int) -> None:
    with _active_lock:
        _active_procs.pop(pid, None)


def cancel_pipeline(task_entry: dict) -> None:
    """Завершает фоновый процесс по PID, сохранённому в task_entry."""
    pid = task_entry.get("pid")
    if not pid:
        return
    with _active_lock:
        proc = _active_procs.get(pid)
    if proc:
        task_entry["cancelled"] = True
        proc.terminate()


@st.cache_data
def load_llm_indicator_ids() -> set:
    """Возвращает множество indicator_id с data_source=llm_analysis из эталона."""
    etalon_path = ROOT / "config" / "etalon_full.json"
    if not etalon_path.exists():
        return set()
    etalon = json.loads(etalon_path.read_text(encoding="utf-8"))
    ids = set()
    for skill in etalon.get("skills", []):
        for lvl in skill.get("levels", {}).values():
            for ind in lvl.get("indicators", []):
                if ind.get("data_source") == "llm_analysis":
                    ids.add(ind["indicator_id"])
    return ids

st.set_page_config(
    page_title="Система оценки компетенций",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    /* Force light theme overrides */
    .stApp { background-color: #FFFFFF; color: #1a1a1a; }
    [data-testid="stSidebar"] { background-color: #F8F9FA; }
    [data-testid="stSidebar"] * { color: #1a1a1a; }
    .stMarkdown, .stMarkdown p, .stMarkdown li, .stMarkdown span { color: #1a1a1a; }
    h1, h2, h3, h4, h5, h6 { color: #111827 !important; }
    .stCaption, .stCaption p { color: #4B5563 !important; }
    [data-testid="stMetricValue"] { color: #111827 !important; }
    [data-testid="stMetricLabel"] { color: #374151 !important; }
    .stTabs [data-baseweb="tab"] { color: #374151; }
    .stTabs [aria-selected="true"] { color: #4C9BE8 !important; }
    .stExpander summary span { color: #1F2937 !important; }
    div[data-testid="stDataFrame"] { color: #1a1a1a; }
</style>
""", unsafe_allow_html=True)

# ─── Константы ────────────────────────────────────────────────────────────────

MEETS_THRESHOLD = 0.7

BLOCK_LABELS = {
    "hard":    "Hard Skills — технические",
    "process": "Process Skills — процессные",
    "soft":    "Soft Skills — поведенческие",
}

BLOCK_COLORS = {
    "hard":    "#4C9BE8",
    "process": "#F4A261",
    "soft":    "#2A9D8F",
}

SCORE_RANGES = [
    (0.85, 1.00, "Отлично",         "Компетенция освоена значительно выше ожиданий грейда",             "#2A9D8F"),
    (0.70, 0.85, "Соответствует",   "Компетенция освоена на уровне ожиданий грейда (meets)",             "#57CC99"),
    (0.50, 0.70, "Близко к норме",  "Небольшое отставание; достаточно усилий одного квартала",           "#F4A261"),
    (0.30, 0.50, "Ниже ожиданий",   "Заметное отставание; требуется целенаправленное развитие",          "#E76F51"),
    (0.00, 0.30, "Критично",        "Навык практически не подтверждён артефактами; приоритет развития",  "#C1121F"),
]

LOW_DATA_COLOR = "#9E9E9E"  # серый для статуса low_data

GRADE_DESCRIPTIONS = {
    "Junior": "Специалист только начинает самостоятельную работу. "
              "Выполняет задачи по образцу, требует наставничества.",
    "Middle": "Самостоятельно решает задачи в рамках своего стека. "
              "Участвует в Code Review, ведёт PR без постоянного контроля.",
    "Senior": "Проектирует решения, принимает архитектурные решения в команде. "
              "Менторит Junior/Middle, формирует стандарты.",
    "Lead":   "Принимает решения на уровне нескольких команд. "
              "Отвечает за техническую стратегию продукта.",
}

DATA_SOURCE_DESCRIPTIONS = {
    "git_commits":     "История коммитов (сообщения, частота, авторство)",
    "git_files":       "Структура файлов, которые изменял разработчик",
    "git_diff":        "Статистика изменений (additions, deletions, файлы)",
    "github_prs":      "Pull Requests: описание, ревьюеры, комментарии",
    "github_reviews":  "Активность как ревьюер в чужих PR",
    "bpm_tasks":       "Задачи в системе управления проектами (BPM/Jira)",
    "hr_interview":    "Ответы на вопросы HR-интервью",
    "llm_analysis":    "LLM-оценка текстовых артефактов (описания PR, комментарии)",
    "repo_structure":  "Структура репозитория (наличие Dockerfile, CI, тестов)",
    "ast_analysis":    "Анализ исходного кода (type hints, async, паттерны)",
}

FORMULA_EXPLANATION = """
**Формула оценки навыка:**

`skill_score = min( (met_expected + 0.5 × met_next) / total_expected , 1.0 )`

| Член формулы | Смысл |
|---|---|
| `met_expected` | Число выполненных индикаторов **ожидаемого** уровня |
| `total_expected` | Всего индикаторов на ожидаемом уровне (знаменатель) |
| `met_next` | Число выполненных индикаторов **следующего** уровня (бонус) |
| `× 0.5` | Бонус засчитывается вполовину — «превышение ожиданий» важно, но основа — ожидаемый уровень |
| `min(..., 1.0)` | Балл не превышает 1.0 даже при большом бонусе |

**Статус «meets»** присваивается при `skill_score ≥ 0.70`

**Интегральный балл** = среднее арифметическое всех skill_score × 100
"""


# ─── Утилиты ──────────────────────────────────────────────────────────────────

def load_result() -> dict | None:
    path = ROOT / "data" / "actual_profiles" / "evaluation_result.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return None


def load_llm_details() -> dict:
    path = ROOT / "data" / "actual_profiles" / "employee_profile.json"
    if path.exists():
        profile = json.loads(path.read_text(encoding="utf-8"))
        return profile.get("llm_details", {})
    return {}


def score_color(score: float) -> str:
    for lo, hi, _, _, color in SCORE_RANGES:
        if lo <= score <= hi:
            return color
    return "#9CA3AF"


def score_label(score: float) -> str:
    for lo, hi, label, _, _ in SCORE_RANGES:
        if lo <= score <= hi:
            return label
    return "—"


def score_desc(score: float) -> str:
    for lo, hi, _, desc, _ in SCORE_RANGES:
        if lo <= score <= hi:
            return desc
    return ""


def operator_human(op: str) -> str:
    return {">=": "≥", "<=": "≤", ">": ">", "<": "<", "==": "="}.get(op, op)


def _save_to_history(repo: str, author: str, mode: str) -> None:
    """Сохраняет результат оценки в SQLite-историю (вызывается из потока)."""
    eval_path    = ROOT / "data" / "actual_profiles" / "evaluation_result.json"
    profile_path = ROOT / "data" / "actual_profiles" / "employee_profile.json"
    if not eval_path.exists():
        return
    eval_data   = json.loads(eval_path.read_text(encoding="utf-8"))
    llm_details = {}
    if profile_path.exists():
        llm_details = json.loads(
            profile_path.read_text(encoding="utf-8")
        ).get("llm_details", {})
    save_assessment(eval_data, repo=repo, author=author,
                    mode=mode, llm_details=llm_details)


def launch_pipeline(task_entry: dict, repo: str, author: str,
                    grade: str, mode: str,
                    use_real: bool, force_refetch: bool = False,
                    weights: dict | None = None) -> None:
    """
    Запускает пайплайн в фоновом потоке (неблокирующий).

    Обновляет task_entry["status"] / task_entry["pid"] по мере выполнения.
    UI читает session_state и перерисовывается через auto-rerun.
    """
    def _worker():
        # ── Шаг 1: получение данных GitHub (если нужно) ──────────────────
        if use_real:
            cached   = get_cached_data_info(repo, author)
            data_dir = str(dev_data_dir(author).relative_to(ROOT))
            if force_refetch or cached is None:
                fetch_proc = subprocess.Popen(
                    [sys.executable, "src/github_importer.py",
                     "--repo", repo, "--author", author, "--out", data_dir],
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                    cwd=str(ROOT),
                )
                pid = fetch_proc.pid
                task_entry["pid"]   = pid
                task_entry["phase"] = "Загрузка данных GitHub..."
                _register_proc(pid, fetch_proc)
                _, stderr = fetch_proc.communicate()
                _unregister_proc(pid)
                task_entry["pid"] = None

                if fetch_proc.returncode != 0 and not task_entry.get("cancelled"):
                    task_entry["status"] = "FAILURE"
                    task_entry["error"]  = stderr.decode("utf-8", errors="replace")
                    return
                if task_entry.get("cancelled"):
                    task_entry["status"] = "CANCELLED"
                    return

            cmd = [sys.executable, "main.py", "--use-agents",
                   "--mode", mode, "--grade", grade, "--data-dir", data_dir,
                   "--repo", repo, "--author", author]
        else:
            cmd = [sys.executable, "main.py", "--use-agents",
                   "--mode", mode, "--grade", grade,
                   "--repo", repo, "--author", author]

        # Добавляем веса блоков если заданы
        if weights:
            cmd += [
                "--weight-hard",    str(weights.get("hard",    1.0)),
                "--weight-process", str(weights.get("process", 1.0)),
                "--weight-soft",    str(weights.get("soft",    1.0)),
            ]

        # ── Шаг 2: агентный пайплайн ─────────────────────────────────────
        if task_entry.get("cancelled"):
            task_entry["status"] = "CANCELLED"
            return

        pipeline_proc = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            cwd=str(ROOT),
        )
        pid = pipeline_proc.pid
        task_entry["pid"]   = pid
        task_entry["phase"] = "Агентный анализ..."
        _register_proc(pid, pipeline_proc)
        _, stderr = pipeline_proc.communicate()
        _unregister_proc(pid)
        task_entry["pid"] = None

        if task_entry.get("cancelled"):
            task_entry["status"] = "CANCELLED"
            return

        if pipeline_proc.returncode != 0:
            task_entry["status"] = "FAILURE"
            task_entry["error"]  = stderr.decode("utf-8", errors="replace")
            return

        # История уже записана внутри main.py (Worker-to-DB)
        task_entry["status"] = "SUCCESS"
        task_entry["phase"]  = ""

    t = threading.Thread(target=_worker, daemon=True)
    t.start()


# ─── Sidebar ──────────────────────────────────────────────────────────────────

def dev_data_dir(author: str) -> Path:
    return ROOT / "data" / "developers" / author


def get_cached_data_info(repo: str, author: str) -> dict | None:
    """Возвращает мета-информацию о закешированных данных GitHub, если они есть."""
    git_path = dev_data_dir(author) / "git_data.json"
    if not git_path.exists():
        return None
    try:
        d = json.loads(git_path.read_text(encoding="utf-8"))
        mtime = git_path.stat().st_mtime
        import datetime
        fetched_at = datetime.datetime.fromtimestamp(mtime).strftime("%d.%m.%Y %H:%M")
        return {
            "commits":    len(d.get("commits", [])),
            "prs":        len(d.get("pull_requests", [])),
            "author":     d.get("author_name", author),
            "fetched_at": fetched_at,
        }
    except Exception:
        return None


def _load_hrm_employees() -> list[dict]:
    """Загружает список сотрудников из HRM-фикстуры."""
    hrm_path = ROOT / "data" / "hrm" / "employees.json"
    if not hrm_path.exists():
        return []
    try:
        data = json.loads(hrm_path.read_text(encoding="utf-8"))
        return data.get("employees", [])
    except Exception:
        return []


def render_sidebar() -> tuple:
    st.sidebar.title("⚙️ Инициализация аудита")

    # ── HRM: выбор сотрудника из мастер-данных ────────────────────────────────
    st.sidebar.markdown("---")
    st.sidebar.subheader("Сотрудник (HRM)")

    employees = _load_hrm_employees()
    hrm_employee = None

    if employees:
        emp_options = {
            f"{e['full_name']} ({e['grade']}, {e['team']})": e
            for e in employees
        }
        selected_label = st.sidebar.selectbox(
            "Выбрать из HRM", ["— ввести вручную —"] + list(emp_options.keys())
        )
        if selected_label != "— ввести вручную —":
            hrm_employee = emp_options[selected_label]
            st.sidebar.caption(
                f"Должность: {hrm_employee['position']}  \n"
                f"Отдел: {hrm_employee['department']}  \n"
                f"Менеджер: {hrm_employee['manager_name']}"
            )
    else:
        st.sidebar.caption("_HRM-фикстура не найдена (data/hrm/employees.json)_")

    # ── Источник данных ────────────────────────────────────────────────────────
    st.sidebar.markdown("---")
    st.sidebar.subheader("Источник данных")
    use_real = st.sidebar.toggle("Реальные данные (GitHub)", value=True)

    # Подставляем github_login из HRM, если выбран сотрудник
    default_author = hrm_employee["github_login"] if hrm_employee else "dubusster"

    repo = author = ""
    force_refetch = False
    if use_real:
        repo   = st.sidebar.text_input("Репозиторий (owner/repo)", value="igorbenav/fastcrud")
        author = st.sidebar.text_input("GitHub логин автора", value=default_author)

        cached = get_cached_data_info(repo, author)
        if cached:
            st.sidebar.success(
                f"📦 Данные уже загружены\n\n"
                f"Автор: **{cached['author']}** · "
                f"{cached['commits']} коммитов · {cached['prs']} PR\n\n"
                f"Загружено: {cached['fetched_at']}"
            )
            force_refetch = st.sidebar.checkbox("🔄 Загрузить заново с GitHub",
                                                value=False)
        else:
            st.sidebar.info("Данные не загружены. При запуске будет выполнен импорт с GitHub.")

    st.sidebar.markdown("---")
    st.sidebar.subheader("Параметры оценки")
    grade = st.sidebar.selectbox(
        "Грейд оцениваемого", ["Junior", "Middle", "Senior", "Lead"], index=1
    )
    st.sidebar.caption(GRADE_DESCRIPTIONS[grade])

    mode = st.sidebar.radio("Режим агентов", ["rules", "llm"], index=0,
                            help="rules — детерминированный; llm — с LLM-анализом текстов (~5 мин)")

    # ── Веса блоков компетенций ────────────────────────────────────────────────
    st.sidebar.markdown("---")
    st.sidebar.subheader("Веса блоков компетенций")
    st.sidebar.caption(
        "Определяют вклад каждой группы в итоговый балл. "
        "Увеличьте вес, если блок важнее для вашей компании."
    )
    w_hard    = st.sidebar.slider("Hard Skills",    min_value=0.1, max_value=3.0, value=1.0, step=0.1, key="w_hard")
    w_process = st.sidebar.slider("Process Skills", min_value=0.1, max_value=3.0, value=1.0, step=0.1, key="w_process")
    w_soft    = st.sidebar.slider("Soft Skills",    min_value=0.1, max_value=3.0, value=1.0, step=0.1, key="w_soft")

    # Показываем нормализованный вклад каждого блока
    total_w = w_hard + w_process + w_soft
    st.sidebar.markdown(
        f"<small style='color:#6B7280'>Вклад в балл: "
        f"Hard {w_hard/total_w*100:.0f}% · "
        f"Process {w_process/total_w*100:.0f}% · "
        f"Soft {w_soft/total_w*100:.0f}%</small>",
        unsafe_allow_html=True,
    )
    weights = {"hard": w_hard, "process": w_process, "soft": w_soft}

    st.sidebar.markdown("---")

    col1, col2 = st.sidebar.columns(2)
    run_btn  = col1.button("▶ Запустить", use_container_width=True, type="primary")
    load_btn = col2.button("↺ Загрузить", use_container_width=True,
                           help="Загрузить последний сохранённый результат")

    return use_real, repo, author, grade, mode, run_btn, load_btn, force_refetch, weights


# ─── Основной экран ───────────────────────────────────────────────────────────

def render_header(data: dict):
    name  = data.get("employee_name", "—")
    eid   = data.get("employee_id", "—")
    grade = data.get("expected_grade", "—")
    score = data.get("overall_score", 0)
    period = data.get("period", {})
    p_start = period.get("start", "")[:10]
    p_end   = period.get("end", "")[:10]

    st.title("📊 Система оценки компетенций")
    st.caption(f"Разработчик: **{name}** ({eid}) · Грейд: **{grade}** · "
               f"Период: {p_start} — {p_end}")


def render_overall_score(data: dict):
    score  = data.get("overall_score", 0)
    skills = data.get("skills", {})
    meets  = sum(1 for s in skills.values() if s["status"] == "meets")
    total  = len(skills)
    grade  = data.get("expected_grade", "Middle")

    col_gauge, col_meta, col_legend = st.columns([3, 2, 3])

    with col_gauge:
        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=score,
            number={"suffix": " / 100", "font": {"size": 36}},
            gauge={
                "axis": {"range": [0, 100], "tickwidth": 1},
                "bar": {"color": score_color(score / 100)},
                "steps": [
                    {"range": [0,  30],  "color": "#FFE5E5"},
                    {"range": [30, 50],  "color": "#FFF0E5"},
                    {"range": [50, 70],  "color": "#FFFBE5"},
                    {"range": [70, 85],  "color": "#E5F5F0"},
                    {"range": [85, 100], "color": "#E5F5EE"},
                ],
                "threshold": {
                    "line": {"color": "#2A9D8F", "width": 3},
                    "thickness": 0.75, "value": 70,
                },
            },
            title={"text": "Интегральный балл"},
        ))
        fig.update_layout(height=260, margin=dict(t=40, b=10, l=20, r=20))
        st.plotly_chart(fig, use_container_width=True)

    with col_meta:
        st.metric("Meets / Всего", f"{meets} / {total}",
                  help="Число компетенций со статусом «meets» (skill_score ≥ 0.70)")
        st.metric("Статус", score_label(score / 100))
        st.metric("Порог «meets»", "70 / 100")
        pct_meets = round(meets / total * 100) if total else 0
        st.progress(pct_meets / 100, text=f"{pct_meets}% компетенций соответствуют")

    with col_legend:
        st.markdown("**Шкала интерпретации баллов**")
        for lo, hi, label, desc, color in SCORE_RANGES:
            st.markdown(
                f'<div style="border-left:4px solid {color};padding:4px 8px;'
                f'margin-bottom:6px;border-radius:3px">'
                f'<b>{int(lo*100)}–{int(hi*100)}</b> — {label}<br>'
                f'<small style="color:#6B7280">{desc}</small></div>',
                unsafe_allow_html=True,
            )


def render_block_summary(skills: dict, data: dict | None = None):
    st.markdown("---")
    st.subheader("Результаты по блокам компетенций")

    blocks: dict[str, list] = {}
    for s in skills.values():
        t = s["type"]
        blocks.setdefault(t, []).append(s["skill_score"])

    # Веса из результата (если есть) — для отображения в карточке
    weights_used = (data or {}).get("weights_used", {})
    total_w = sum(weights_used.values()) if weights_used else 3.0

    cols = st.columns(3)
    block_order = ["hard", "process", "soft"]

    for col, btype in zip(cols, block_order):
        scores = blocks.get(btype, [])
        avg    = sum(scores) / len(scores) if scores else 0
        meets  = sum(1 for sc in scores if sc >= MEETS_THRESHOLD)
        color  = BLOCK_COLORS[btype]
        wt     = weights_used.get(btype, 1.0)
        pct    = round(wt / total_w * 100) if total_w else 33

        with col:
            st.markdown(
                f'<div style="border-top:4px solid {color};padding:12px;'
                f'border-radius:6px;background:#F0F2F6">'
                f'<b style="color:#1a1a1a">{BLOCK_LABELS[btype]}</b><br>'
                f'<span style="font-size:2em;font-weight:bold;color:{color}">'
                f'{avg*100:.1f}%</span><br>'
                f'<small style="color:#4B5563">Meets: {meets}/{len(scores)} · '
                f'<b>Вес: {wt:.1f} ({pct}%)</b></small>'
                f'</div>',
                unsafe_allow_html=True,
            )
            st.progress(avg, text="")

    # Объяснение блоков
    with st.expander("ℹ️ Что означает каждый блок?"):
        st.markdown("""
| Блок | Что оценивается | Источники данных |
|---|---|---|
| **Hard Skills** | Владение конкретными технологиями: Python, SQL, Docker, CI/CD и т.д. | git-история, структура файлов, AST-метрики |
| **Process Skills** | Соблюдение инженерных практик: качество коммитов, PR, Code Review | git-коммиты, Pull Requests, BPM-задачи |
| **Soft Skills** | Поведенческие факторы по SFIA v9: коммуникация, принятие решений, лидерство | HR-интервью (yes/no вопросы) |
        """)


def render_skills_table(skills: dict):
    st.markdown("---")
    st.subheader("Все компетенции")

    with st.expander("ℹ️ Как читать таблицу"):
        st.markdown("""
- **Met / Total** — сколько индикаторов ожидаемого уровня выполнено
- **Бонус (next)** — выполненные индикаторы *следующего* уровня (учитываются с весом 0.5)
- **Score** — итоговый балл по формуле
- **Статус** — `meets` если score ≥ 0.70, иначе `below`
        """)

    rows = []
    for sid, s in skills.items():
        coverage = s.get("coverage", 1.0)
        rows.append({
            "Компетенция":    s["display_name"],
            "Блок":           BLOCK_LABELS.get(s["type"], s["type"]),
            "Ожид. уровень":  s["expected_level_key"],
            "Данные / Всего": f"{s.get('met_count', s.get('total_with_data', s['met_expected']))} / {s['total_expected']}",
            "Met":            s["met_expected"],
            "Coverage":       coverage,
            "Score":          s["skill_score"],
            "Статус":         s["status"],
        })

    df = pd.DataFrame(rows)

    def color_row(row):
        if row["Статус"] == "low_data":
            return [f"background-color:#E5E7EB; color:#6B7280"] * len(row)
        color = score_color(row["Score"])
        return [f"background-color:{color}22; color:#1a1a1a"] * len(row)

    styled = (
        df.style
        .apply(color_row, axis=1)
        .format({"Score": "{:.3f}", "Coverage": "{:.0%}"})
    )
    st.dataframe(styled, use_container_width=True, height=620)

    low_data_count = sum(1 for s in skills.values() if s.get("status") == "low_data")
    if low_data_count:
        st.caption(
            f"⚪ **{low_data_count} навыков** отмечены как *low_data* (серые строки) — "
            "покрытие данными < 30%. Это означает отсутствие задач по данной технологии "
            "в анализируемом репозитории, а не отсутствие навыка у разработчика. "
            "Эти навыки исключены из расчёта интегрального балла."
        )


def render_detail(skills: dict, llm_details: dict, key_prefix: str = "main",
                  show_header: bool = True):
    if show_header:
        st.markdown("---")
        st.subheader("Детализация по компетенциям")
        st.caption("Раскройте любую компетенцию чтобы увидеть все проверенные индикаторы")

    has_llm = bool(llm_details)
    llm_sources = {v["source"] for v in llm_details.values() if "source" in v}
    if has_llm and "openrouter" in llm_sources:
        st.success(f"🤖 LLM-объяснения доступны для **{len(llm_details)}** индикаторов "
                   f"(источник: OpenRouter). Раскройте компетенцию чтобы увидеть reasoning.")

    block_filter = st.radio(
        "Показать блок:",
        ["Все", "Hard", "Process", "Soft", "Только below", "Только meets"],
        horizontal=True,
        key=f"block_filter_{key_prefix}",
    )

    for sid, s in skills.items():
        btype  = s["type"]
        status = s["status"]
        score  = s["skill_score"]
        color  = score_color(score)

        if block_filter == "Hard"         and btype != "hard":    continue
        if block_filter == "Process"      and btype != "process": continue
        if block_filter == "Soft"         and btype != "soft":    continue
        if block_filter == "Только below" and status != "below":  continue
        if block_filter == "Только meets" and status != "meets":  continue

        coverage = s.get("coverage", 1.0)
        if status == "low_data":
            badge = "⚪"
        elif status == "meets":
            badge = "✅"
        else:
            badge = "⚠️"
        label = (f"{badge} **{s['display_name']}** — "
                 f"{s['met_expected']}/{s['total_expected']} met · "
                 f"coverage {coverage:.0%} · "
                 f"score {score:.3f} · "
                 f"{'нет данных' if status == 'low_data' else score_label(score)}")

        with st.expander(label):
            c1, c2, c3, c4, c5 = st.columns(5)
            c1.metric("Skill Score",   f"{score:.3f}")
            c2.metric("Met / Данные",  f"{s['met_expected']} / {s.get('met_count', s.get('total_with_data', '?'))}")
            c3.metric("Всего инд.",    s["total_expected"])
            c4.metric("Coverage",      f"{coverage:.0%}")
            c5.metric("Статус",        status.upper())

            st.progress(min(score, 1.0))

            # Пояснение для low_data
            if status == "low_data":
                st.warning(
                    f"⚪ **Недостаточно данных для оценки** (покрытие {coverage:.0%} < 30%).\n\n"
                    "Это не означает отсутствие навыка — в анализируемом репозитории "
                    "просто нет задач, требующих применения данной технологии. "
                    "Навык исключён из расчёта интегрального балла."
                )
            else:
                if s.get("expected_level_desc"):
                    st.info(f"**Ожидаемый уровень {s['expected_level_key']}:** {s['expected_level_desc']}")
                st.markdown(
                    f'<div style="border-left:4px solid {color};padding:8px 12px;'
                    f'border-radius:4px;margin:8px 0">'
                    f'<b>{score_label(score)}</b> — {score_desc(score)}'
                    f'</div>',
                    unsafe_allow_html=True,
                )

            # Индикаторы без данных — отдельная секция
            no_data_inds = [i for i in s.get("indicators_detail", []) if not i.get("has_data")]
            if no_data_inds:
                st.caption(
                    f"ℹ️ {len(no_data_inds)} индикаторов без данных (исключены из расчёта): " +
                    ", ".join(f"`{i['indicator_id']}`" for i in no_data_inds[:5]) +
                    ("..." if len(no_data_inds) > 5 else "")
                )

            # Таблица индикаторов
            inds = s.get("indicators_detail", [])
            if inds:
                st.markdown("**Индикаторы ожидаемого уровня:**")
                llm_ids = load_llm_indicator_ids()
                ind_rows = []
                for ind in inds:
                    src      = ind.get("data_source", "")
                    src_desc = DATA_SOURCE_DESCRIPTIONS.get(src, src)
                    is_llm   = ind["indicator_id"] in llm_ids
                    w        = ind.get("weight", 1.0)
                    is_crit  = w >= 2.0
                    ind_rows.append({
                        "🤖": "🤖" if is_llm else "",
                        "✓":          "✅" if ind["met"] else ("⚪" if not ind.get("has_data", True) else "❌"),
                        "Индикатор":  ind.get("description") or ind["indicator_id"],
                        "Вес":        f"{'⚡ ' if is_crit else ''}{w:.1f}",
                        "Источник":   src_desc,
                        "Условие":    f"{operator_human(ind['operator'])} {ind['threshold']}",
                        "Факт":       "нет данных" if not ind.get("has_data", True) else str(ind.get("actual_value", "—")),
                    })
                ind_df = pd.DataFrame(ind_rows)

                def color_ind(row):
                    if row["Факт"] == "нет данных":
                        return ["background-color:#F3F4F6; color:#6B7280"] * len(row)
                    if row["✓"] == "✅":
                        return ["background-color:#D1FAE5; color:#065F46"] * len(row)
                    return ["background-color:#FEE2E2; color:#991B1B"] * len(row)

                st.dataframe(
                    ind_df.style.apply(color_ind, axis=1),
                    use_container_width=True,
                    hide_index=True,
                )

                # ── LLM-объяснения ────────────────────────────────────────
                llm_inds = [
                    ind for ind in inds
                    if ind["indicator_id"] in llm_details
                ]
                if llm_inds:
                    st.markdown("---")
                    st.markdown("**🤖 Объяснения LLM по текстовым индикаторам:**")
                    for ind in llm_inds:
                        llm = llm_details[ind["indicator_id"]]
                        reasoning  = llm.get("reasoning", "")
                        confidence = llm.get("confidence", None)
                        evidence   = llm.get("evidence_refs", [])
                        score_llm  = llm.get("score", None)
                        source     = llm.get("source", "llm")

                        icon  = "✅" if score_llm else "❌"
                        desc  = ind.get("description") or ind["indicator_id"]
                        color = "#C3E6CB" if score_llm else "#F5C6CB"
                        tcolor= "#155724" if score_llm else "#721c24"
                        conf_str = f"{int(confidence * 100)}%" if confidence is not None else "—"
                        verdict  = "Выполнен" if score_llm else "Не выполнен"
                        ev_str   = " · ".join(f"`{e}`" for e in evidence) if evidence else "—"

                        # Показываем как карточку без вложенного expander
                        st.markdown(
                            f'<div style="border:1px solid {color};border-left:5px solid {tcolor};'
                            f'background:{color}55;border-radius:6px;padding:10px 14px;margin:6px 0">'
                            f'<b style="color:{tcolor}">{icon} {desc}</b><br>'
                            f'<small>Источник: <code>{source}</code> &nbsp;|&nbsp; '
                            f'Уверенность: <b>{conf_str}</b> &nbsp;|&nbsp; '
                            f'Вывод: <b>{verdict}</b></small>'
                            f'</div>',
                            unsafe_allow_html=True,
                        )
                        if reasoning:
                            st.info(f"💬 **Reasoning:** {reasoning}")
                        if evidence:
                            st.markdown("📎 **Артефакты:** " + ev_str)
                        if source == "stub":
                            st.warning(
                                "Режим `rules`: LLM не вызывалась. "
                                "Запустите с `--mode llm` для реального анализа."
                            )
                        st.markdown("")  # отступ между записями
            else:
                st.caption("Детализация индикаторов недоступна")


def render_formula():
    st.markdown("---")
    st.subheader("Формула и методология оценки")
    st.markdown(FORMULA_EXPLANATION)

    with st.expander("📖 Типы индикаторов и источников данных"):
        src_rows = [
            (src, desc) for src, desc in DATA_SOURCE_DESCRIPTIONS.items()
        ]
        st.table(pd.DataFrame(src_rows, columns=["Источник (data_source)", "Описание"]))

    with st.expander("📖 Типы операторов сравнения"):
        st.markdown("""
| Оператор | Смысл | Пример |
|---|---|---|
| `>=` | Фактическое значение не ниже порога | commit_count >= 20 |
| `<=` | Фактическое значение не выше порога | pr_no_description_ratio <= 0.2 |
| `==` | Точное совпадение (для bool/string) | has_ci == True |
| `>` / `<` | Строгое неравенство | avg_review_comments > 0 |
| `==` (str) | Строковое совпадение | hr_answer == "yes" |
        """)


def render_radar_chart(data: dict, key: str = "radar"):
    """
    Лепестковая диаграмма (Radar / Spider Chart) — Экран 2.

    Отображает наложение реального профиля навыков на эталонные требования
    стандарта SFIA v9: синяя область — фактический профиль разработчика,
    пунктирная зелёная линия — порог «meets» (70%).
    """
    skills = data.get("skills", {})
    if not skills:
        st.info("Данных для построения диаграммы нет.")
        return

    # Группируем по типу для наглядности: hard → process → soft
    order = ["hard", "process", "soft"]
    ordered = sorted(
        skills.values(),
        key=lambda s: (order.index(s["type"]) if s["type"] in order else 9, s["display_name"])
    )

    categories  = [s["display_name"] for s in ordered]
    actual      = [round(s["skill_score"] * 100, 1) for s in ordered]
    etalon_line = [70.0] * len(ordered)          # линия порога «meets»
    colors_list = [
        BLOCK_COLORS.get(s["type"], "#9CA3AF") for s in ordered
    ]

    # Замыкаем контур (первая точка = последняя)
    cats_closed    = categories + [categories[0]]
    actual_closed  = actual     + [actual[0]]
    etalon_closed  = etalon_line + [etalon_line[0]]

    fig = go.Figure()

    # Фактический профиль — заливка
    fig.add_trace(go.Scatterpolar(
        r=actual_closed,
        theta=cats_closed,
        fill="toself",
        fillcolor="rgba(76, 155, 232, 0.2)",
        line=dict(color="#4C9BE8", width=2),
        name="Фактический профиль",
        hovertemplate="%{theta}: <b>%{r:.1f}%</b><extra></extra>",
    ))

    # Порог «meets» — пунктир
    fig.add_trace(go.Scatterpolar(
        r=etalon_closed,
        theta=cats_closed,
        line=dict(color="#2A9D8F", width=2, dash="dash"),
        name="Порог «meets» (70%)",
        hoverinfo="skip",
    ))

    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 100],
                ticksuffix="%",
                tickvals=[20, 40, 60, 70, 80, 100],
                gridcolor="#E0E0E0",
            ),
            angularaxis=dict(
                tickfont=dict(size=10, color="#1F2937"),
                direction="clockwise",
            ),
            bgcolor="#F9FAFB",
        ),
        showlegend=True,
        legend=dict(orientation="h", y=-0.15),
        margin=dict(t=30, b=60, l=60, r=60),
        height=520,
        paper_bgcolor="white",
    )

    st.plotly_chart(fig, use_container_width=True, key=key)

    # Подпись с разбивкой по блокам
    col_h, col_p, col_s = st.columns(3)
    for col, btype in zip([col_h, col_p, col_s], ["hard", "process", "soft"]):
        block_skills = [s for s in skills.values() if s["type"] == btype]
        if not block_skills:
            continue
        avg   = sum(s["skill_score"] for s in block_skills) / len(block_skills) * 100
        meets = sum(1 for s in block_skills if s["status"] == "meets")
        color = BLOCK_COLORS[btype]
        col.markdown(
            f'<div style="border-top:3px solid {color};padding:8px 0 4px">'
            f'<b>{BLOCK_LABELS[btype]}</b><br>'
            f'<span style="font-size:1.4em;color:{color}"><b>{avg:.1f}%</b></span> '
            f'<span style="color:#6B7280;font-size:0.9em">· meets {meets}/{len(block_skills)}</span>'
            f'</div>',
            unsafe_allow_html=True,
        )


def render_export_button(data: dict):
    """Кнопка экспорта отчёта (UC-7)."""
    md_path = ROOT / "data" / "reports" / "report.md"
    name    = data.get("employee_name", "developer")
    eid     = data.get("employee_id", "DEV")
    grade   = data.get("expected_grade", "Middle")
    score   = data.get("overall_score", 0)

    col_dl, col_info = st.columns([2, 5])
    if md_path.exists():
        col_dl.download_button(
            label="📄 Скачать отчёт (MD)",
            data=md_path.read_bytes(),
            file_name=f"assessment_{eid}_{grade}.md",
            mime="text/markdown",
            use_container_width=True,
        )
        col_info.caption(
            f"Отчёт: **{name}** · грейд **{grade}** · балл **{score:.1f}/100**  \n"
            f"Файл: `data/reports/report.md`"
        )
    else:
        col_dl.button("📄 Отчёт недоступен", disabled=True, use_container_width=True)
        col_info.caption("Запустите оценку — отчёт создаётся автоматически.")


def render_task_status():
    """
    Таблица статусов фоновых задач — Экран 1.

    Показывает задачи, запущенные в текущей сессии Streamlit,
    с цветовой индикацией и кнопкой отмены для PROCESSING.
    """
    tasks: list[dict] = st.session_state.get("celery_tasks", [])
    if not tasks:
        return

    st.markdown("#### Фоновые задачи")
    STATUS_STYLE = {
        "PENDING":    ("⏳", "#FFF3CD", "#856404"),
        "PROCESSING": ("🔄", "#CCE5FF", "#004085"),
        "SUCCESS":    ("✅", "#D4EDDA", "#155724"),
        "FAILURE":    ("❌", "#F8D7DA", "#721C24"),
        "CANCELLED":  ("🚫", "#E2E3E5", "#383D41"),
    }

    has_processing = any(t.get("status") == "PROCESSING" for t in tasks)

    for i, task in enumerate(reversed(tasks)):
        status  = task.get("status", "PENDING")
        phase   = task.get("phase", "")
        icon, bg, fg = STATUS_STYLE.get(status, ("❓", "#E5E7EB", "#374151"))
        started = task.get("started_at", "—")
        grade   = task.get("grade", "—")
        mode    = task.get("mode", "—")
        label   = phase if (status == "PROCESSING" and phase) else status

        if status == "PROCESSING":
            col_info, col_btn = st.columns([6, 1])
        else:
            col_info = st.container()
            col_btn  = None

        with col_info:
            st.markdown(
                f'<div style="background:{bg};color:{fg};border-radius:6px;'
                f'padding:8px 14px;margin-bottom:6px;font-size:0.9em">'
                f'{icon} <b>{label}</b> &nbsp;|&nbsp; '
                f'Грейд: <b>{grade}</b> &nbsp;|&nbsp; '
                f'Режим: <b>{mode}</b> &nbsp;|&nbsp; '
                f'Запущено: {started}'
                f'</div>',
                unsafe_allow_html=True,
            )
        if col_btn is not None:
            with col_btn:
                if st.button("Отменить", key=f"cancel_{i}_{started}"):
                    cancel_pipeline(task)
                    st.rerun()

        if status == "FAILURE" and task.get("error"):
            with st.expander("Подробности ошибки"):
                st.code(task["error"], language="text")

    return has_processing


def render_history():
    st.markdown("---")
    st.subheader("История оценок")

    rows = get_all_assessments()
    if not rows:
        st.info("История пуста. Запустите оценку — результат автоматически сохранится здесь.")
        return

    # ── Фильтры ──────────────────────────────────────────────────────────
    authors = sorted({r["author"] for r in rows if r["author"]})
    grades  = sorted({r["grade"]  for r in rows if r["grade"]})
    repos   = sorted({r["repo"]   for r in rows if r["repo"]})

    fc1, fc2, fc3 = st.columns(3)
    f_author = fc1.multiselect("Разработчик", authors, default=authors)
    f_grade  = fc2.multiselect("Грейд",        grades,  default=grades)
    f_repo   = fc3.multiselect("Репозиторий",  repos,   default=repos)

    filtered = [
        r for r in rows
        if r["author"] in f_author
        and r["grade"]  in f_grade
        and r["repo"]   in f_repo
    ]

    if not filtered:
        st.warning("Нет записей по выбранным фильтрам.")
        return

    # ── Сводная таблица ───────────────────────────────────────────────────
    st.markdown(f"**Найдено записей: {len(filtered)}**")
    table_rows = []
    for r in filtered:
        date = r["created_at"][:10] if r["created_at"] else "—"
        time_str = r["created_at"][11:16] if len(r["created_at"]) > 10 else ""
        table_rows.append({
            "Дата":        f"{date} {time_str}",
            "Разработчик": r["author"],
            "Репозиторий": r["repo"] or "—",
            "Грейд":       r["grade"],
            "Режим":       r["mode"],
            "Балл":        r["overall_score"],
            "Meets":       f"{r['meets_count']}/{r['total_skills']}",
            "Hard %":      r["hard_avg"],
            "Process %":   r["process_avg"],
            "Soft %":      r["soft_avg"],
        })

    df = pd.DataFrame(table_rows)

    def color_score(val):
        if val >= 70: return "background-color:#D1FAE5;color:#065F46"
        if val >= 50: return "background-color:#FEF3C7;color:#92400E"
        return "background-color:#FEE2E2;color:#991B1B"

    _styler = df.style
    _call = _styler.map if hasattr(_styler, "map") else _styler.applymap
    styled = _call(
        color_score, subset=["Балл", "Hard %", "Process %", "Soft %"]
    ).format({"Балл": "{:.2f}", "Hard %": "{:.1f}", "Process %": "{:.1f}", "Soft %": "{:.1f}"})

    st.dataframe(styled, use_container_width=True, hide_index=True)

    # ── Динамика для выбранного разработчика ──────────────────────────────
    st.markdown("---")
    st.subheader("Динамика прогресса")

    dc1, dc2 = st.columns([2, 1])
    selected_author = dc1.selectbox("Разработчик", authors)
    all_history = get_history_for_author(selected_author)
    available_grades = sorted({r["grade"] for r in all_history if r["grade"]})
    selected_grade = dc2.selectbox("Грейд", available_grades) if available_grades else None

    history = [r for r in all_history if r["grade"] == selected_grade] if selected_grade else all_history

    if len(history) < 2:
        st.info(
            f"Для **{selected_author}** / **{selected_grade}** "
            f"{'пока только ' + str(len(history)) + ' запись' if history else 'нет записей'}. "
            "Нужно минимум 2 оценки с одинаковым грейдом для отображения динамики."
        )
    else:
        dates  = [r["created_at"][:16].replace("T", " ") for r in history]
        scores = [r["overall_score"]   for r in history]
        hard_s = [r["hard_avg"]        for r in history]
        proc_s = [r["process_avg"]     for r in history]
        soft_s = [r["soft_avg"]        for r in history]

        fig = go.Figure()
        fig.add_trace(go.Scatter(x=dates, y=scores, name="Общий балл",
                                 line=dict(color="#4C9BE8", width=3),
                                 mode="lines+markers+text",
                                 text=[f"{s:.1f}" for s in scores],
                                 textposition="top center"))
        fig.add_trace(go.Scatter(x=dates, y=hard_s, name="Hard",
                                 line=dict(color="#4C9BE8", dash="dot"),
                                 mode="lines+markers"))
        fig.add_trace(go.Scatter(x=dates, y=proc_s, name="Process",
                                 line=dict(color="#F4A261", dash="dot"),
                                 mode="lines+markers"))
        fig.add_trace(go.Scatter(x=dates, y=soft_s, name="Soft",
                                 line=dict(color="#2A9D8F", dash="dot"),
                                 mode="lines+markers"))
        fig.add_hline(y=70, line_dash="dash", line_color="green",
                      annotation_text="Порог meets (70%)")
        fig.update_layout(
            title=f"Динамика — {selected_author} / {selected_grade}",
            yaxis=dict(range=[0, 105], title="Балл (%)"),
            xaxis_title="Дата оценки",
            height=400,
            legend=dict(orientation="h", yanchor="bottom", y=1.02),
        )
        st.plotly_chart(fig, use_container_width=True)

        last, prev = history[-1], history[-2]
        delta = last["overall_score"] - prev["overall_score"]
        d1, d2, d3 = st.columns(3)
        d1.metric("Последний балл",   f"{last['overall_score']:.2f}",
                  delta=f"{delta:+.2f} к предыдущему")
        d2.metric("Hard (последний)", f"{last['hard_avg']:.1f}%",
                  delta=f"{last['hard_avg'] - prev['hard_avg']:+.1f}%")
        d3.metric("Soft (последний)", f"{last['soft_avg']:.1f}%",
                  delta=f"{last['soft_avg'] - prev['soft_avg']:+.1f}%")

    # ── Просмотр конкретной оценки ───────────────────────────────────────
    st.markdown("---")
    st.subheader("Просмотр отчёта по оценке")

    options = {
        f"#{r['id']}  {r['created_at'][:16]}  —  {r['author']}  ({r['grade']}, {r['overall_score']:.1f}%)": r
        for r in filtered
    }
    selected_label = st.selectbox("Выберите оценку:", list(options.keys()))
    selected_rec = options[selected_label]

    skills_stored = json.loads(selected_rec["skills_json"])
    llm_stored    = json.loads(selected_rec["llm_json"] or "{}")

    report_tab1, report_tab2, report_tab3, report_tab4 = st.tabs([
        "🎯 Радар", "📋 Компетенции", "🔍 Детализация", "📈 Интерпретация"
    ])
    hist_data = {
        "overall_score":  selected_rec["overall_score"],
        "expected_grade": selected_rec["grade"],
        "skills":         skills_stored,
    }
    with report_tab1:
        render_radar_chart(hist_data, key="radar_history")
    with report_tab2:
        render_skills_table(skills_stored)
    with report_tab3:
        render_detail(skills_stored, llm_details=llm_stored, key_prefix=f"hist_{selected_rec['id']}")
    with report_tab4:
        render_interpretation(hist_data)

    # ── Сравнение разработчиков ───────────────────────────────────────────
    if len(authors) >= 2:
        st.markdown("---")
        st.subheader("Сравнение разработчиков")
        compare = st.multiselect("Выберите для сравнения", authors,
                                 default=authors[:min(4, len(authors))])
        if compare:
            # Берём последнюю оценку каждого
            last_by_author = {}
            for r in rows:
                a = r["author"]
                if a in compare:
                    if a not in last_by_author:
                        last_by_author[a] = r

            categories = ["Hard", "Process", "Soft", "Общий"]
            fig2 = go.Figure()
            for a, rec in last_by_author.items():
                fig2.add_trace(go.Bar(
                    name=a,
                    x=categories,
                    y=[rec["hard_avg"], rec["process_avg"],
                       rec["soft_avg"], rec["overall_score"]],
                    text=[f"{v:.1f}%" for v in [
                        rec["hard_avg"], rec["process_avg"],
                        rec["soft_avg"], rec["overall_score"]]],
                    textposition="outside",
                ))
            fig2.add_hline(y=70, line_dash="dash", line_color="green",
                           annotation_text="Порог meets (70%)")
            fig2.update_layout(
                barmode="group",
                title="Сравнение последних оценок",
                yaxis=dict(range=[0, 115], title="Балл (%)"),
                height=420,
            )
            st.plotly_chart(fig2, use_container_width=True)


def render_interpretation(data: dict):
    st.markdown("---")
    st.subheader("Интерпретация результатов")

    skills = data.get("skills", {})
    score  = data.get("overall_score", 0)
    grade  = data.get("expected_grade", "Middle")

    # Сильные стороны
    top = sorted(skills.values(), key=lambda s: s["skill_score"], reverse=True)[:5]
    st.markdown("#### Сильные стороны (топ-5 по баллу)")
    for s in top:
        color = score_color(s["skill_score"])
        st.markdown(
            f'<div style="border-left:4px solid {color};padding:6px 12px;'
            f'margin-bottom:4px;border-radius:3px">'
            f'<b>{s["display_name"]}</b> — {s["skill_score"]:.3f} ({score_label(s["skill_score"])})'
            f'</div>',
            unsafe_allow_html=True,
        )

    # Зоны роста
    st.markdown("#### Зоны роста (топ-5 с наибольшим gap)")
    bottom = sorted(
        [s for s in skills.values() if s["status"] == "below"],
        key=lambda s: s["skill_score"]
    )[:5]
    for s in bottom:
        gap = round((MEETS_THRESHOLD - s["skill_score"]) * s["total_expected"], 1)
        color = score_color(s["skill_score"])
        st.markdown(
            f'<div style="border-left:4px solid {color};padding:6px 12px;'
            f'margin-bottom:4px;border-radius:3px">'
            f'<b>{s["display_name"]}</b> — {s["skill_score"]:.3f} · '
            f'до порога не хватает ~{gap:.1f} индикаторов'
            f'</div>',
            unsafe_allow_html=True,
        )

    # Вывод
    st.markdown("#### Общая интерпретация")
    if score >= 85:
        verdict = ("Разработчик **значительно превышает** ожидания грейда. "
                   "Рекомендуется рассмотреть повышение грейда.")
    elif score >= 70:
        verdict = ("Разработчик **соответствует** грейду. "
                   "Профиль компетенций сбалансирован.")
    elif score >= 50:
        verdict = (f"Разработчик **частично соответствует** грейду {grade}. "
                   "Имеются выраженные зоны роста, требующие внимания в ближайший квартал.")
    elif score >= 30:
        verdict = (f"Разработчик **не соответствует** грейду {grade}. "
                   "Необходима программа развития с регулярным контролем прогресса.")
    else:
        verdict = ("Подтверждённых артефактов крайне мало. "
                   "Возможно, источник данных неполон или не отражает реальный стек.")

    st.info(verdict)

    st.caption(
        "⚠️ Данная оценка основана только на артефактах, доступных в анализируемом репозитории. "
        "Навыки, не отражённые в репозитории, не могут быть оценены автоматически."
    )


# ─── Точка входа ──────────────────────────────────────────────────────────────

def main():
    use_real, repo, author, grade, mode, run_btn, load_btn, force_refetch, weights = render_sidebar()

    # ── Экран 1: Инициализация аудита ─────────────────────────────────────────
    render_header_static()

    if run_btn:
        import datetime
        task_entry = {
            "status":     "PROCESSING",
            "phase":      "Запуск...",
            "pid":        None,
            "grade":      grade,
            "mode":       mode,
            "started_at": datetime.datetime.now().strftime("%H:%M:%S"),
            "cancelled":  False,
            "error":      "",
        }
        if "celery_tasks" not in st.session_state:
            st.session_state.celery_tasks = []
        st.session_state.celery_tasks.append(task_entry)
        launch_pipeline(task_entry, repo, author, grade, mode, use_real, force_refetch, weights=weights)

    # Таблица задач: возвращает True если есть активные
    has_processing = render_task_status()

    # Пока пайплайн работает — автоматически обновляем страницу
    if has_processing:
        import time as _time
        _time.sleep(2)
        st.rerun()

    data = load_result()

    if load_btn:
        if data:
            st.success("Результат загружен!")
        else:
            st.error("Файл evaluation_result.json не найден. Сначала запустите оценку.")

    if data is None:
        st.info(
            "Результатов пока нет. Нажмите **▶ Запустить** для запуска оценки "
            "или **↺ Загрузить** если оценка уже была выполнена ранее."
        )
        st.markdown(FORMULA_EXPLANATION)
        render_history()
        return

    render_header(data)
    render_overall_score(data)

    llm_details = load_llm_details()

    # ── Три экрана в виде вкладок ─────────────────────────────────────────────
    tab1, tab2, tab3, tab4 = st.tabs([
        "🎯 Профиль грейдирования",       # Экран 2: радар + интерпретация + экспорт
        "🔍 Динамика и детализация",       # Экран 3: Time Series + Expanders Hard/Proc/Soft
        "📋 Таблица компетенций",          # Сводная таблица
        "📐 Методология",                  # Формула
    ])

    # ── Экран 2: Аналитический профиль грейдирования ─────────────────────────
    with tab1:
        st.subheader("Лепестковый профиль компетенций")
        st.caption(
            "Синяя область — фактический профиль разработчика. "
            "Пунктир — порог «meets» (70%). Превышение пунктира = компетенция освоена."
        )
        render_radar_chart(data, key="radar_current")

        st.markdown("---")
        col_exp, col_btn = st.columns([5, 2])
        with col_exp:
            render_interpretation(data)
        with col_btn:
            st.markdown("#### Экспорт отчёта")
            render_export_button(data)

    # ── Экран 3: Динамика и детализация ──────────────────────────────────────
    with tab2:
        # Хронологический блок (Time Series)
        st.subheader("Хронологический блок — динамика компетенций")
        _render_inline_dynamics(author if use_real else "")

        # Блок декомпозиции — Expanders по контурам
        st.markdown("---")
        st.subheader("Блок декомпозиции по контурам")
        st.caption(
            "Индикаторы со статусом **INSUFFICIENT_DATA** (серые) — "
            "нет артефактов в источнике, навык не может быть оценён автоматически."
        )
        for btype, blabel in BLOCK_LABELS.items():
            block_skills = {
                sid: s for sid, s in data["skills"].items() if s["type"] == btype
            }
            if not block_skills:
                continue
            color = BLOCK_COLORS[btype]
            avg   = sum(s["skill_score"] for s in block_skills.values()) / len(block_skills)
            st.markdown(
                f'<div style="border-left:5px solid {color};padding:6px 12px;'
                f'margin:12px 0 4px;border-radius:3px;background:#F0F2F6">'
                f'<b style="color:{color}">{blabel}</b> '
                f'<span style="color:#4B5563">— среднее {avg*100:.1f}%</span>'
                f'</div>',
                unsafe_allow_html=True,
            )
            render_detail(block_skills, llm_details, key_prefix=f"screen3_{btype}",
                          show_header=False)

    # ── Таблица компетенций ───────────────────────────────────────────────────
    with tab3:
        render_block_summary(data["skills"], data=data)
        render_skills_table(data["skills"])

    # ── Методология ───────────────────────────────────────────────────────────
    with tab4:
        render_formula()
        st.markdown("---")
        render_history()


def render_header_static():
    """Заголовок системы (показывается до загрузки результатов)."""
    st.title("📊 Система оценки компетенций ИТ-специалистов")
    st.caption("Прототип v1.0 · ПНИПУ · 2026")


def _render_inline_dynamics(author: str):
    """Time Series динамики в контексте Экрана 3 (без полной истории)."""
    from src.db import get_history_for_author, get_authors
    available = get_authors()

    if not available:
        st.info("История оценок пуста. Выполните несколько оценок для отображения динамики.")
        return

    ic1, ic2 = st.columns([2, 1])
    sel_author = ic1.selectbox(
        "Разработчик для анализа динамики",
        options=available,
        index=available.index(author) if author in available else 0,
        key="dynamics_author_select",
    )
    all_history = get_history_for_author(sel_author)
    avail_grades = sorted({r["grade"] for r in all_history if r["grade"]})
    sel_grade = ic2.selectbox("Грейд", avail_grades, key="dynamics_grade_select") if avail_grades else None
    history = [r for r in all_history if r["grade"] == sel_grade] if sel_grade else all_history

    if len(history) < 2:
        st.info(
            f"Для **{sel_author}** / **{sel_grade}** "
            f"{'пока ' + str(len(history)) + ' запись' if history else 'нет записей'}. "
            "Нужно минимум 2 оценки с одинаковым грейдом."
        )
        return

    dates  = [r["created_at"][:16].replace("T", " ") for r in history]
    scores = [r["overall_score"]   for r in history]
    hard_s = [r["hard_avg"]        for r in history]
    proc_s = [r["process_avg"]     for r in history]
    soft_s = [r["soft_avg"]        for r in history]

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=dates, y=scores, name="Общий балл",
        line=dict(color="#4C9BE8", width=3),
        mode="lines+markers+text",
        text=[f"{s:.1f}" for s in scores],
        textposition="top center",
    ))
    for vals, name, color in [
        (hard_s, "Hard",    "#4C9BE8"),
        (proc_s, "Process", "#F4A261"),
        (soft_s, "Soft",    "#2A9D8F"),
    ]:
        fig.add_trace(go.Scatter(
            x=dates, y=vals, name=name,
            line=dict(color=color, dash="dot", width=1.5),
            mode="lines+markers",
        ))
    fig.add_hline(y=70, line_dash="dash", line_color="#2A9D8F",
                  annotation_text="Порог meets (70)")
    fig.update_layout(
        title=f"Динамика — {sel_author} / {sel_grade}",
        yaxis=dict(range=[0, 105], title="Балл (%)"),
        xaxis_title="Дата",
        height=380,
        legend=dict(orientation="h", y=-0.2),
        margin=dict(t=40, b=60),
    )
    st.plotly_chart(fig, use_container_width=True)

    if len(history) >= 2:
        last, prev = history[-1], history[-2]
        delta = last["overall_score"] - prev["overall_score"]
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Последний балл",  f"{last['overall_score']:.1f}",  f"{delta:+.1f}")
        c2.metric("Hard",            f"{last['hard_avg']:.1f}%",
                  f"{last['hard_avg'] - prev['hard_avg']:+.1f}%")
        c3.metric("Process",         f"{last['process_avg']:.1f}%",
                  f"{last['process_avg'] - prev['process_avg']:+.1f}%")
        c4.metric("Soft",            f"{last['soft_avg']:.1f}%",
                  f"{last['soft_avg'] - prev['soft_avg']:+.1f}%")


if __name__ == "__main__":
    main()
