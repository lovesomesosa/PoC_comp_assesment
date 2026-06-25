"""Импортёр-стратегия из JSON-файлов (синтетика и pre-fetched реальные данные)."""

from pathlib import Path

from src.importers.base import BaseDataImporter, SourceData
from src.utils import load_json


def _build_artifacts(git_data: dict, bpm_data: dict) -> dict:
    """Строит artifacts-словарь из git_data и bpm_data когда artifacts.json отсутствует."""
    pr_descriptions = [
        {
            "pr_id":     f"PR#{pr.get('id', i)}",
            "title":     pr.get("title", ""),
            "body":      pr.get("body", "") or "",
            "author_id": pr.get("author_id", ""),
        }
        for i, pr in enumerate(git_data.get("pull_requests", []))
    ]

    review_comments = [
        {
            "pr_id":           f"PR#{c.get('pr_id', '')}",
            "comment_id":      f"c{i}",
            "author_id":       c.get("author_id", ""),
            "target_author_id": c.get("target_author_id", ""),
            "body":            c.get("body", "") or "",
        }
        for i, c in enumerate(git_data.get("review_comments", []))
    ]

    bpm_comments = [
        {
            "task_id": t.get("id", f"T{i}"),
            "body":    (t.get("description") or t.get("risk_comment") or "").strip(),
        }
        for i, t in enumerate(bpm_data.get("tasks", []))
        if t.get("description") or t.get("risk_comment")
    ]

    files = git_data.get("files", {})
    return {
        "employee_id":              git_data.get("author_id", ""),
        "pr_descriptions":          pr_descriptions,
        "review_comments_by_author": review_comments,
        "bpm_comments":             bpm_comments,
        "dockerfile_content":       files.get("dockerfile_content", ""),
        "readme_content":           files.get("readme_content", ""),
        "adr_content":              "",
    }


class FixtureImporter(BaseDataImporter):
    """
    Стратегия загрузки данных из заранее подготовленных JSON-файлов.

    Используется для:
    - синтетического датасета (data/synthetic/)
    - реальных данных, скачанных через github_importer.py (data/real/)

    subject_id и period игнорируются — данные уже находятся в data_dir.
    Переопределяет fetch() для загрузки artifacts.json напрямую,
    не пересобирая его через _build_artifacts().
    """

    def __init__(self, data_dir: Path):
        self.data_dir = Path(data_dir)

    # ── Реализация контракта BaseDataImporter ─────────────────────────────────

    async def fetch_commits(self, subject_id: str, period_start: str, period_end: str) -> list[dict]:
        """Читает список коммитов из git_data.json."""
        git = load_json(str(self.data_dir / "git_data.json"))
        return git.get("commits", [])

    async def fetch_pull_requests(self, subject_id: str, period_start: str, period_end: str) -> list[dict]:
        """Читает список PR из git_data.json."""
        git = load_json(str(self.data_dir / "git_data.json"))
        return git.get("pull_requests", [])

    async def fetch_task_metadata(self, subject_id: str, period_start: str, period_end: str) -> list[dict]:
        """Читает метаданные задач из bpm_data.json."""
        bpm = load_json(str(self.data_dir / "bpm_data.json"))
        return bpm.get("tasks", [])

    # ── Переопределение шаблонного fetch() ────────────────────────────────────

    async def fetch(self, subject_id: str, period_start: str, period_end: str) -> SourceData:
        """
        Загружает полные JSON-файлы целиком (git_data, bpm_data, artifacts).

        Переопределение необходимо, так как JSON-фикстуры содержат
        рафинированную структуру (ветки, ast_metrics и т.д.) и
        предсобранный artifacts.json, которые нельзя восстановить из
        минимальных полей commits/prs/tasks.
        """
        git_path  = self.data_dir / "git_data.json"
        bpm_path  = self.data_dir / "bpm_data.json"
        art_path  = self.data_dir / "artifacts.json"

        if not git_path.exists():
            raise FileNotFoundError(f"git_data.json не найден в {self.data_dir}")
        if not bpm_path.exists():
            raise FileNotFoundError(f"bpm_data.json не найден в {self.data_dir}")

        git_data = load_json(str(git_path))
        bpm_data = load_json(str(bpm_path))
        artifacts = load_json(str(art_path)) if art_path.exists() else _build_artifacts(git_data, bpm_data)

        return SourceData(
            git_data=git_data,
            bpm_data=bpm_data,
            artifacts=artifacts,
        )
