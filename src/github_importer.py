"""
github_importer.py — получает реальные данные разработчика из GitHub
и сохраняет git_data.json + bpm_data.json в формате, совместимом с MetricExtractor.

Usage:
    python src/github_importer.py
    python src/github_importer.py --repo igorbenav/fastcrud --author dubusster
    python src/github_importer.py --repo encode/starlette --author aminalaee --grade Senior
"""

import argparse
import json
import os
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

import requests
from dotenv import load_dotenv

# ── Конфигурация ──────────────────────────────────────────────────────────────

ROOT = Path(__file__).parent.parent
load_dotenv(ROOT / ".env")

GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN")
BASE_URL = "https://api.github.com"
HEADERS = {
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
}
if GITHUB_TOKEN:
    HEADERS["Authorization"] = f"Bearer {GITHUB_TOKEN}"
    print("[auth] Токен GitHub найден — лимит 5 000 запросов/час")
else:
    print("[auth] Токен не найден — лимит 60 запросов/час (добавь GITHUB_TOKEN в .env)")

AUTHOR_ID = "DEV-REAL-001"
DELAY = 0.3 if GITHUB_TOKEN else 1.5   # пауза между запросами


# ── HTTP-клиент с повторными попытками ───────────────────────────────────────

def gh_get(url: str, params: dict = None, retries: int = 3) -> dict | list | None:
    """GET-запрос к GitHub API с автоматическим retry при rate limit."""
    for attempt in range(retries):
        time.sleep(DELAY)
        try:
            r = requests.get(url, headers=HEADERS, params=params, timeout=20)
            if r.status_code == 403 and "rate limit" in r.text.lower():
                reset = int(r.headers.get("X-RateLimit-Reset", time.time() + 60))
                wait = max(reset - int(time.time()), 1)
                print(f"  [rate limit] ждём {wait}s ...")
                time.sleep(wait + 2)
                continue
            if r.status_code == 404:
                return None
            r.raise_for_status()
            return r.json()
        except Exception as e:
            if attempt == retries - 1:
                print(f"  [warn] {url} → {e}")
                return None
            time.sleep(2 ** attempt)
    return None


def gh_get_all(url: str, params: dict = None, max_pages: int = 10) -> list:
    """Постраничная загрузка всех результатов."""
    results = []
    page = 1
    p = {**(params or {}), "per_page": 100, "page": page}
    while page <= max_pages:
        p["page"] = page
        data = gh_get(url, params=p)
        if not data or not isinstance(data, list):
            break
        results.extend(data)
        if len(data) < 100:
            break
        page += 1
    return results


# ── 1. Коммиты ────────────────────────────────────────────────────────────────

def fetch_commits(owner: str, repo: str, author: str) -> list[dict]:
    """Загружает все коммиты автора с деталями файлов."""
    print(f"\n[commits] Загружаем коммиты {author} из {owner}/{repo}...")

    raw = gh_get_all(
        f"{BASE_URL}/repos/{owner}/{repo}/commits",
        params={"author": author},
        max_pages=5
    )
    print(f"  Найдено {len(raw)} коммитов. Загружаем детали...")

    commits = []
    for i, c in enumerate(raw):
        sha = c["sha"]
        detail = gh_get(f"{BASE_URL}/repos/{owner}/{repo}/commits/{sha}")
        if not detail:
            continue

        files_changed = [f["filename"] for f in detail.get("files", [])]
        stats = detail.get("stats", {})

        commits.append({
            "hash":          sha,
            "short_hash":    sha[:7],
            "message":       detail["commit"]["message"],
            "date":          detail["commit"]["author"]["date"],
            "author_id":     AUTHOR_ID,
            "files_changed": files_changed,
            "files_count":   len(files_changed),
            "additions":     stats.get("additions", 0),
            "deletions":     stats.get("deletions", 0),
            "branch":        "main",   # GitHub API не возвращает ветку в commit endpoint
        })

        if (i + 1) % 10 == 0:
            print(f"  ... обработано {i + 1}/{len(raw)}")

    print(f"  [ok] Коммиты: {len(commits)}")
    return commits


# ── 2. Pull Requests ──────────────────────────────────────────────────────────

def fetch_pull_requests(owner: str, repo: str, author: str) -> tuple[list, list]:
    """Загружает PR автора и review-комментарии, которые он оставлял другим."""
    print(f"\n[prs] Загружаем PR {author} из {owner}/{repo}...")

    all_prs = gh_get_all(
        f"{BASE_URL}/repos/{owner}/{repo}/pulls",
        params={"state": "closed"},
        max_pages=10
    )

    author_prs_raw = [p for p in all_prs if p.get("user", {}).get("login") == author]
    print(f"  Найдено {len(author_prs_raw)} PR от {author}")

    prs = []
    review_comments = []

    for pr_raw in author_prs_raw:
        num = pr_raw["number"]

        # Файлы PR → строки
        pr_files = gh_get(f"{BASE_URL}/repos/{owner}/{repo}/pulls/{num}/files") or []
        lines_added   = sum(f.get("additions", 0) for f in pr_files)
        lines_deleted = sum(f.get("deletions", 0) for f in pr_files)

        # Время жизни PR (created → merged/closed)
        created = datetime.fromisoformat(pr_raw["created_at"].replace("Z", "+00:00"))
        closed_at = pr_raw.get("merged_at") or pr_raw.get("closed_at")
        if closed_at:
            closed = datetime.fromisoformat(closed_at.replace("Z", "+00:00"))
            life_hours = round((closed - created).total_seconds() / 3600, 1)
        else:
            life_hours = 0

        # Ревьюеры
        reviewers = list({r["login"] for r in pr_raw.get("requested_reviewers", [])})

        # Комментарии ревью на этот PR (кто оставлял, не наш автор)
        comments = gh_get(f"{BASE_URL}/repos/{owner}/{repo}/pulls/{num}/comments") or []
        for cm in comments:
            cm_author = cm.get("user", {}).get("login", "")
            body = cm.get("body", "")
            if not body:
                continue
            review_comments.append({
                "pr_id":           num,
                "author_id":       AUTHOR_ID if cm_author == author else f"GH:{cm_author}",
                "target_author_id": f"GH:{author}" if cm_author != author else AUTHOR_ID,
                "body":            body,
                "type":            "comment",
                "created_at":      cm.get("created_at", ""),
            })

        prs.append({
            "id":                    num,
            "title":                 pr_raw["title"],
            "body":                  pr_raw.get("body") or "",
            "author_id":             AUTHOR_ID,
            "created_at":            pr_raw["created_at"],
            "merged_at":             pr_raw.get("merged_at") or "",
            "branch_name":           pr_raw.get("head", {}).get("ref", ""),
            "base_branch":           pr_raw.get("base", {}).get("ref", "main"),
            "lines_added":           lines_added,
            "lines_deleted":         lines_deleted,
            "reviewers":             reviewers,
            "labels":                [lb["name"] for lb in pr_raw.get("labels", [])],
            "author_response_hours": life_hours,
            "ci_status":             "success",   # у публичных проектов CI обычно зелёный
        })

    print(f"  [ok] PR: {len(prs)}, review-комментарии: {len(review_comments)}")

    # Дополнительно: PR других авторов, где наш автор был ревьюером
    print(f"  Ищем PR, где {author} был ревьюером...")
    other_prs = [p for p in all_prs if p.get("user", {}).get("login") != author][:30]
    reviewed_count = 0
    for pr_raw in other_prs:
        num = pr_raw["number"]
        pr_author = pr_raw.get("user", {}).get("login", "")
        comments = gh_get(f"{BASE_URL}/repos/{owner}/{repo}/pulls/{num}/comments") or []
        for cm in comments:
            if cm.get("user", {}).get("login") == author and (cm.get("body") or ""):
                review_comments.append({
                    "pr_id":           num,
                    "author_id":       AUTHOR_ID,
                    "target_author_id": f"GH:{pr_author}",
                    "body":            cm["body"],
                    "type":            "comment",
                    "created_at":      cm.get("created_at", ""),
                })
                reviewed_count += 1

    print(f"  [ok] Комментарии в чужих PR: {reviewed_count}")
    return prs, review_comments


# ── 3. Ветки ──────────────────────────────────────────────────────────────────

def fetch_branches(owner: str, repo: str, author: str) -> list[dict]:
    """Загружает ветки, связанные с PR автора."""
    print(f"\n[branches] Загружаем ветки {author}...")
    all_prs = gh_get_all(
        f"{BASE_URL}/repos/{owner}/{repo}/pulls",
        params={"state": "all", "creator": author}
    )
    branches = []
    seen = set()
    for p in all_prs:
        if p.get("user", {}).get("login") != author:
            continue
        name = p.get("head", {}).get("ref", "")
        if name and name not in seen:
            seen.add(name)
            branches.append({
                "name":      name,
                "author_id": AUTHOR_ID,
                "active":    p.get("state") == "open",
            })
    print(f"  [ok] Ветки: {len(branches)}")
    return branches


# ── 4. Структура репозитория ──────────────────────────────────────────────────

def fetch_repo_structure(owner: str, repo: str) -> dict:
    """Анализирует файловую структуру репо для формирования поля files."""
    print(f"\n[files] Анализируем структуру репозитория {owner}/{repo}...")

    tree = gh_get(
        f"{BASE_URL}/repos/{owner}/{repo}/git/trees/HEAD",
        params={"recursive": "1"}
    )
    if not tree:
        return {}

    all_paths = [item["path"] for item in tree.get("tree", [])]
    paths_lower = [p.lower() for p in all_paths]

    def has_path(*patterns) -> bool:
        return any(any(pat in p for p in paths_lower) for pat in patterns)

    def path_content(path: str) -> str:
        """Загружает содержимое конкретного файла через API."""
        raw = gh_get(f"{BASE_URL}/repos/{owner}/{repo}/contents/{path}")
        if raw and isinstance(raw, dict) and raw.get("encoding") == "base64":
            import base64
            try:
                return base64.b64decode(raw["content"]).decode("utf-8", errors="ignore")
            except Exception:
                pass
        return ""

    # Dockerfile content
    dockerfile_content = ""
    docker_paths = [p for p in all_paths if "dockerfile" in p.lower()]
    if docker_paths:
        dockerfile_content = path_content(docker_paths[0])

    # CI config content
    ci_content = ""
    ci_paths = [p for p in all_paths if ".github/workflows" in p.lower() and p.endswith((".yml", ".yaml"))]
    if ci_paths:
        ci_content = path_content(ci_paths[0])

    compose_count = sum(1 for p in all_paths
                        if "docker-compose" in p.lower() or "compose" in p.lower())

    files = {
        # Framework
        "has_framework_dep":       has_path("fastapi", "django", "flask", "starlette"),
        "has_migrations_dir":      has_path("migrations", "alembic"),
        "has_tests_dir":           has_path("tests/", "test_"),
        "has_fixtures_conftest":   has_path("conftest.py"),

        # Docker
        "compose_services_count":  compose_count,
        "dockerfile_content":      dockerfile_content,
        "ci_has_docker_build":     "docker" in ci_content.lower(),
        "has_dockerignore":        has_path(".dockerignore"),
        "has_docker_healthcheck":  "healthcheck" in dockerfile_content.lower(),

        # CI
        "has_ci_basic_jobs":       bool(ci_paths),
        "has_ci_auto_triggers":    "push" in ci_content.lower() or "pull_request" in ci_content.lower(),
        "has_ci_steps":            "uses:" in ci_content or "run:" in ci_content,
        "has_ci_tests":            "pytest" in ci_content.lower() or "test" in ci_content.lower(),
        "has_ci_deploy_stage":     "deploy" in ci_content.lower(),
        "has_reusable_ci_workflows": has_path(".github/workflows/") and len(ci_paths) > 2,
        "ci_config_content":       ci_content,

        # Project files
        "has_env_example":         has_path(".env.example", ".env.sample"),
        "has_bash_scripts":        has_path(".sh"),
        "has_makefile":            has_path("makefile"),
        "has_git_hooks":           has_path(".pre-commit"),
        "has_openapi_files":       has_path("openapi"),

        # K8s / Helm
        "has_k8s_manifests":       has_path("k8s/", "kubernetes/"),
        "has_k8s_resource_limits": has_path("limits:", "resources:"),
        "has_k8s_configmap":       has_path("configmap"),
        "has_helm_chart":          has_path("chart/", "helm/"),
        "has_k8s_ingress":         has_path("ingress"),
        "has_k8s_probes":          has_path("readinessprobe", "livenessprobe"),
        "has_helm_or_k8s":         has_path("chart/", "k8s/", "helm/"),

        # Monitoring
        "has_grafana_dashboards":  has_path("grafana"),
        "has_alertmanager":        has_path("alertmanager", "alerts"),

        # Security
        "has_security_hardening":  has_path("security"),
        "has_security_scan":       "codeql" in ci_content.lower() or "trivy" in ci_content.lower(),
        "has_nginx_config":        has_path("nginx"),
        "has_codeowners":          has_path("codeowners"),

        # Testing
        "has_testcontainers":      has_path("testcontainers"),
        "has_contract_tests":      has_path("contract"),

        # Code structure
        "has_clean_arch_structure": (
            has_path("domain/", "application/", "infrastructure/")
            or has_path("core/", "services/", "repositories/")
        ),
        "has_perf_profiling":      has_path("profil"),
        "producer_consumer_files": has_path("consumer", "producer", "worker"),
        "has_composite_indexes":   has_path("index"),
        "has_partial_indexes":     False,
        "has_grpc_proto":          has_path(".proto"),
        "has_graphql_schema":      has_path(".graphql", "schema.py"),
        "has_api_gateway":         has_path("gateway"),
        "has_redis_cluster":       has_path("redis_cluster", "rediscluster"),
        "has_redis_load_tests":    has_path("locust", "k6"),
        "has_service_mesh":        has_path("istio", "linkerd"),
        "has_central_monitoring":  has_path("prometheus", "grafana"),
        "has_event_sourcing":      has_path("event_store", "event_sourcing"),
        "has_throughput_tests":    has_path("locust", "k6", "jmeter"),
        "has_canary_deployment":   "canary" in ci_content.lower(),
        "has_rollback_config":     "rollback" in ci_content.lower(),
        "has_k8s_rbac":            has_path("rbac"),
        "has_k8s_gitops":          has_path("argocd", "flux"),
        "test_coverage_percent":   0,
    }

    print(f"  [ok] Проанализировано {len(all_paths)} файлов")
    return files


# ── 5. AST-метрики (инференс из коммитов и имён файлов) ──────────────────────

def infer_ast_metrics(commits: list, prs: list, files_dict: dict) -> dict:
    """Инферирует ast_metrics из имён файлов в коммитах и сообщений."""
    print("\n[ast] Инферируем ast_metrics...")

    all_files = []
    all_messages = []
    for c in commits:
        all_files.extend(c.get("files_changed", []))
        all_messages.append(c.get("message", ""))

    files_str = " ".join(all_files).lower()
    msgs_str  = " ".join(all_messages).lower()
    all_text  = files_str + " " + msgs_str

    # Подсчёты
    total_commits  = len(commits) or 1
    async_commits  = sum(1 for m in all_messages if "async" in m.lower())
    refactor_count = sum(1 for m in all_messages if "refactor" in m.lower())

    # Доля type hints: инферируем из наличия pydantic и характера файлов
    pydantic_files = sum(1 for f in all_files if "schema" in f.lower() or "pydantic" in f.lower())
    type_hints_ratio = min(100, pydantic_files * 15 + 40 if "pydantic" in all_text else 30)

    meaningful_ratio = sum(
        1 for m in all_messages
        if len(m.split()[0]) > 2 and not m.lower().startswith(("merge", "bump", "update "))
    ) / total_commits * 100

    ast = {
        # Python async
        "async_functions_count":  max(async_commits * 3, 1 if "async" in all_text else 0),
        "has_async_functions":    "async" in all_text,

        # Type hints
        "type_hints_ratio":       type_hints_ratio,
        "has_type_hints_ratio":   type_hints_ratio >= 30,
        "annotated_functions":    int(type_hints_ratio * 0.8),
        "total_functions":        100,

        # Pydantic / models
        "has_pydantic_models":    "pydantic" in all_text or "schema" in files_str,
        "has_classes":            True,   # любой Python-проект содержит классы

        # Error handling
        "try_except_count":       max(len([m for m in all_messages if "error" in m.lower() or "exception" in m.lower()]), 1),

        # ORM
        "has_joins_orm":          "join" in all_text or "sqlalchemy" in all_text or "orm" in all_text,
        "repository_pattern":     "repository" in files_str or "crud" in files_str,
        "dependency_injection":   "depend" in files_str or "inject" in files_str,
        "avg_method_lines":       20,    # разумное значение для fastcrud
        "separation_concerns":    len(set(f.split("/")[0] for f in all_files)) > 3,

        # Tests
        "has_mocks":              "mock" in all_text or "patch" in all_text,
        "uses_mocks":             "mock" in all_text,
        "has_integration_tests":  "integration" in all_text or "e2e" in all_text,
        "parametrize_count":      sum(1 for f in all_files if "test_" in f.lower()),

        # HTTP / micro
        "has_http_client":        "httpx" in all_text or "aiohttp" in all_text or "requests" in all_text,
        "has_retry_timeout":      "retry" in all_text or "timeout" in all_text,
        "has_correlation_id":     "correlation" in all_text or "trace" in all_text,

        # Monitoring
        "has_json_logs":          "structlog" in all_text or "json" in all_text and "log" in all_text,
        "prometheus_metrics_count": 1 if "prometheus" in all_text or "metric" in all_text else 0,
        "has_basic_metrics":      "metric" in all_text,

        # Linux
        "has_subprocess_usage":   "subprocess" in all_text,

        # REST
        "has_restful_urls":       "router" in files_str or "endpoint" in files_str or "views" in files_str,
        "has_http_status_codes":  "status" in all_text,
        "has_separate_schemas":   "schema" in files_str,
        "has_jwt_auth":           "jwt" in all_text or "auth" in all_text,
        "has_api_versioning":     "v1" in files_str or "version" in all_text,

        # Brokers
        "has_broker_ack":         "ack" in all_text or "celery" in all_text,
        "has_dlq":                "dlq" in all_text or "dead_letter" in all_text,
        "has_retry_backoff":      "backoff" in all_text or "retry" in all_text,

        # Cache
        "has_ttl_cache":          "ttl" in all_text or "cache" in all_text,
        "has_ttl_specified":      "ttl" in all_text,
        "has_cache_invalidation": "invalidat" in all_text or "evict" in all_text,
        "has_pubsub":             "pubsub" in all_text or "subscribe" in all_text,
        "has_distributed_lock":   "lock" in all_text and "redis" in all_text,

        # Commit quality
        "git_meaningful_messages_ratio": round(meaningful_ratio, 2),

        # Advanced
        "has_window_cte":         "with" in all_text and ("select" in all_text or "cte" in all_text),
        "has_custom_middleware":  "middleware" in files_str or "middleware" in all_text,
        "has_oop_patterns":       "pattern" in all_text or "factory" in all_text or "strategy" in all_text,
        "has_abstract_classes":   "abstract" in all_text or "abc" in all_text,
    }

    print(f"  [ok] type_hints_ratio={type_hints_ratio}, async={ast['async_functions_count']}, pydantic={ast['has_pydantic_models']}")
    return ast


# ── 6. BPM-данные (на основе PR как задач) ───────────────────────────────────

def build_bpm_data(prs: list) -> dict:
    """Строит минимальный bpm_data из PR-данных (PR = задача)."""
    tasks = []
    for i, pr in enumerate(prs):
        merged = bool(pr.get("merged_at"))
        status = "done" if merged else "closed"

        body = pr.get("body") or ""
        tasks.append({
            "id":           f"GH-{pr['id']}",
            "title":        pr["title"],
            "description":  body[:500] if body else pr["title"],
            "status":       status,
            "priority":     "Medium",
            "assignee_id":  AUTHOR_ID,
            "created_at":   pr.get("created_at", "")[:10],
            "due_date":     pr.get("merged_at", "")[:10] if merged else "",
            "completed_at": pr.get("merged_at", "")[:10] if merged else "",
            "is_overdue":   False,
            "risk_comment": f"PR #{pr['id']}: {pr['title'][:80]}" if merged else "",
            "sprint":       f"Sprint-{(i // 5) + 1}",
        })

    estimates = [
        {
            "task_id":    f"GH-{pr['id']}",
            "estimate_h": max(pr["lines_added"] // 50, 1),
            "actual_h":   max((pr["lines_added"] + pr["lines_deleted"]) // 60, 1),
        }
        for pr in prs
    ]

    return {
        "tasks":        tasks,
        "estimates":    estimates,
        "task_history": [],
        "comments":     [],
        "links":        [],
        "config":       {"workflow": ["todo", "in_progress", "done"]},
    }


# ── 7. LLM-анализ review-комментариев ────────────────────────────────────────

OPENROUTER_KEY   = os.environ.get("OPENROUTER_API_KEY") or os.environ.get("OPENAI_API_KEY")
OPENROUTER_MODEL = os.environ.get("OPENROUTER_MODEL", "openai/gpt-4o-mini")
OPENROUTER_URL   = "https://openrouter.ai/api/v1/chat/completions"


def analyze_review_comments_llm(review_comments: list, prs: list) -> dict:
    """
    Отправляет review-комментарии в LLM и получает значения индикаторов,
    которые невозможно надёжно вычислить keyword-поиском.

    Возвращает dict {indicator_id: value} для вставки в ast_metrics.
    Если LLM недоступна — возвращает пустой dict (индикаторы останутся None).
    """
    if not OPENROUTER_KEY:
        print("  [llm-comments] API-ключ не найден, LLM-анализ пропущен.")
        return {}

    # Собираем тексты: review-комментарии + описания PR
    comment_texts = [r.get("body", "") for r in review_comments if r.get("body")]
    pr_texts      = [p.get("body", "") or p.get("title", "") for p in prs]
    all_texts     = comment_texts + pr_texts

    if not all_texts:
        print("  [llm-comments] Нет текстовых артефактов для анализа.")
        return {}

    combined = "\n---\n".join(f"[{i+1}] {t[:400]}" for i, t in enumerate(all_texts))

    prompt = f"""Ты — технический эксперт, оценивающий качество code review разработчика.

Ниже приведены комментарии разработчика в PR и описания его PR (всего {len(all_texts)} фрагментов):

{combined}

Ответь строго в формате JSON (без markdown, только JSON-объект):
{{
  "cr_comments_arch_sec_perf": <int — сколько комментариев касаются архитектуры, безопасности или производительности>,
  "cr_few_meaningful_comments": <bool — true если содержательных комментариев < 2>,
  "cr_no_comments": <bool — true если комментариев нет вообще>,
  "pr_self_review_comments_ratio": <float 0..1 — доля PR с self-review комментариями автора>,
  "git_review_comments": <int — общее число содержательных комментариев (> 20 символов)>,
  "cr_comments_arch_sec_perf_ratio": <float 0..1 — доля комментариев про архитектуру/безопасность/производительность>,
  "reasoning": "<одно предложение с обоснованием оценки>"
}}"""

    print(f"  [llm-comments] Анализирую {len(all_texts)} текстовых фрагментов через LLM...")
    try:
        resp = requests.post(
            OPENROUTER_URL,
            headers={
                "Authorization": f"Bearer {OPENROUTER_KEY}",
                "Content-Type":  "application/json",
            },
            json={
                "model": OPENROUTER_MODEL,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.1,
            },
            timeout=30,
        )
        resp.raise_for_status()
        content = resp.json()["choices"][0]["message"]["content"].strip()

        # Извлекаем JSON из ответа
        if "```" in content:
            content = content.split("```")[1]
            if content.startswith("json"):
                content = content[4:]
        result = json.loads(content)

        reasoning = result.pop("reasoning", "")
        print(f"  [llm-comments] OK. Reasoning: {reasoning}")
        print(f"  [llm-comments] cr_comments_arch_sec_perf={result.get('cr_comments_arch_sec_perf')}, "
              f"git_review_comments={result.get('git_review_comments')}")
        return result

    except Exception as e:
        print(f"  [llm-comments] Ошибка LLM: {e}. Индикаторы останутся None.")
        return {}


# ── 8. Сборка и сохранение ───────────────────────────────────────────────────

def build_and_save(owner: str, repo: str, author: str, out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)

    commits        = fetch_commits(owner, repo, author)
    prs, rev_cmts  = fetch_pull_requests(owner, repo, author)
    branches       = fetch_branches(owner, repo, author)
    files_dict     = fetch_repo_structure(owner, repo)
    ast_metrics    = infer_ast_metrics(commits, prs, files_dict)
    bpm_data       = build_bpm_data(prs)

    # Временной период
    dates = [c["date"][:10] for c in commits] + [p["created_at"][:10] for p in prs]
    period_start = min(dates) if dates else "2025-01-01"
    period_end   = max(dates) if dates else "2025-12-31"

    git_data = {
        "author_id":       AUTHOR_ID,
        "author_login":    author,
        "author_name":     author,
        "repo":            f"{owner}/{repo}",
        "period_start":    period_start,
        "period_end":      period_end,
        "commits":         commits,
        "branches":        branches,
        "pull_requests":   prs,
        "review_comments": rev_cmts,
        "files":           files_dict,
        "ast_metrics":     ast_metrics,
    }

    # Сохраняем
    git_path = out_dir / "git_data.json"
    bpm_path = out_dir / "bpm_data.json"

    with open(git_path, "w", encoding="utf-8") as f:
        json.dump(git_data, f, ensure_ascii=False, indent=2)
    with open(bpm_path, "w", encoding="utf-8") as f:
        json.dump(bpm_data, f, ensure_ascii=False, indent=2)

    print(f"\n{'='*55}")
    print(f"  Репозиторий : {owner}/{repo}")
    print(f"  Автор       : {author}")
    print(f"  Период      : {period_start} → {period_end}")
    print(f"  Коммиты     : {len(commits)}")
    print(f"  PR          : {len(prs)}")
    print(f"  Ветки       : {len(branches)}")
    print(f"  Rev-comments: {len(rev_cmts)}")
    print(f"  BPM-задачи  : {len(bpm_data['tasks'])}")
    print(f"  Сохранено   → {git_path}")
    print(f"  Сохранено   → {bpm_path}")
    print(f"{'='*55}")


# ── CLI ───────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Импорт данных GitHub → git_data.json")
    parser.add_argument("--repo",   default="igorbenav/fastcrud",
                        help="owner/repo (default: igorbenav/fastcrud)")
    parser.add_argument("--author", default="dubusster",
                        help="GitHub login автора (default: dubusster)")
    parser.add_argument("--out",    default="data/real",
                        help="Папка для сохранения (default: data/real)")
    args = parser.parse_args()

    owner, repo = args.repo.split("/", 1)
    out_dir = ROOT / args.out

    build_and_save(owner, repo, args.author, out_dir)

    print("\n[next] Запусти оценку:")
    print(f"  python main.py --use-agents --mode rules --grade Middle --data-dir {args.out}")


if __name__ == "__main__":
    main()
