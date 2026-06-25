"""Импортёр-стратегия через живой GitHub API."""

from pathlib import Path

from src.importers.base import BaseDataImporter, SourceData
from src.github_importer import (
    fetch_commits,
    fetch_pull_requests,
    fetch_branches,
    fetch_repo_structure,
    infer_ast_metrics,
    build_bpm_data,
    AUTHOR_ID,
)


class GitHubImporter(BaseDataImporter):
    """
    Стратегия получения данных разработчика через GitHub API в реальном времени.

    Вся HTTP-логика (rate limit, retry, пагинация) инкапсулирована
    в функциях github_importer.py — этот класс только оркеструет их вызов.
    Переопределяет fetch() для сборки расширенного git_data (ветки,
    структура репо, AST-метрики) и извлечения артефактов из review-комментариев.
    """

    def __init__(self, repo: str, author: str):
        """
        Args:
            repo:   'owner/repo' (например 'igorbenav/fastcrud')
            author: GitHub-логин разработчика
        """
        owner, repo_name = repo.split("/", 1)
        self.owner  = owner
        self.repo   = repo_name
        self.author = author

    # ── Реализация контракта BaseDataImporter ─────────────────────────────────

    async def fetch_commits(self, subject_id: str, period_start: str, period_end: str) -> list[dict]:
        """Запрашивает коммиты автора из GitHub Commits API."""
        return fetch_commits(self.owner, self.repo, self.author)

    async def fetch_pull_requests(self, subject_id: str, period_start: str, period_end: str) -> list[dict]:
        """Запрашивает PR и review-комментарии автора из GitHub Pull Requests API."""
        prs, _review_comments = fetch_pull_requests(self.owner, self.repo, self.author)
        return prs

    async def fetch_task_metadata(self, subject_id: str, period_start: str, period_end: str) -> list[dict]:
        """
        Формирует псевдо-задачи из GitHub PR (surrogate BPM).

        GitHub не является BPM-системой; PR используются как суррогат задач
        до подключения реального трекера (Jira / YouTrack).
        """
        prs, _review_comments = fetch_pull_requests(self.owner, self.repo, self.author)
        bpm = build_bpm_data(prs)
        return bpm.get("tasks", [])

    # ── Переопределение шаблонного fetch() ────────────────────────────────────

    async def fetch(self, subject_id: str, period_start: str, period_end: str) -> SourceData:
        """
        Полный цикл получения данных: коммиты + PR + ветки + структура + AST.

        Переопределение необходимо, чтобы передать review_comments в
        _build_artifacts() и избежать двойных вызовов GitHub API.
        """
        commits              = fetch_commits(self.owner, self.repo, self.author)
        prs, review_comments = fetch_pull_requests(self.owner, self.repo, self.author)
        branches             = fetch_branches(self.owner, self.repo, self.author)
        files_dict           = fetch_repo_structure(self.owner, self.repo)
        ast_metrics          = infer_ast_metrics(commits, prs, files_dict)
        bpm_data             = build_bpm_data(prs)

        dates        = [c["date"][:10] for c in commits] + [p["created_at"][:10] for p in prs]
        period_start = min(dates) if dates else period_start
        period_end   = max(dates) if dates else period_end

        git_data = {
            "author_id":       AUTHOR_ID,
            "author_login":    self.author,
            "author_name":     self.author,
            "repo":            f"{self.owner}/{self.repo}",
            "period_start":    period_start,
            "period_end":      period_end,
            "commits":         commits,
            "branches":        branches,
            "pull_requests":   prs,
            "review_comments": review_comments,
            "files":           files_dict,
            "ast_metrics":     ast_metrics,
        }

        return SourceData(
            git_data=git_data,
            bpm_data=bpm_data,
            artifacts=self._build_artifacts(prs, review_comments),
        )

    def _build_artifacts(self, prs: list, review_comments: list) -> dict:
        """Формирует артефакты из PR-описаний и review-комментариев автора."""
        pr_descriptions = [
            {"pr_id": p["id"], "title": p["title"], "body": p.get("body", "")}
            for p in prs
        ]
        review_by_author = [
            {"pr_id": c["pr_id"], "comment_id": "", "body": c["body"]}
            for c in review_comments
            if c.get("author_id") == AUTHOR_ID
        ]
        return {
            "pr_descriptions":           pr_descriptions,
            "review_comments_by_author": review_by_author,
            "bpm_comments":              [],
            "readme_content":            "",
            "adr_content":               "",
        }
