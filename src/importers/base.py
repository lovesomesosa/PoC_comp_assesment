"""
Абстрактный интерфейс импортёра данных (паттерн «Стратегия»).

BaseDataImporter определяет контракт из трёх методов, изолирующий
бизнес-логику агентов от специфики конкретных платформ:

    fetch_commits()       — цифровые следы из системы контроля версий
    fetch_pull_requests() — данные о code review и слияниях
    fetch_task_metadata() — метаданные задач из BPM/трекера задач

Шаблонный метод fetch() вызывает все три и собирает SourceData.
Конкретные стратегии могут переопределить fetch() для нестандартной
сборки (например, FixtureImporter загружает pre-built artifacts.json).

Преимущества:
    1. Устранение vendor lock-in: переход с GitHub на GitLab = новая стратегия.
    2. Расширяемость (FR-7): новый источник (CI/CD, IDE-плагин) = новый класс.
    3. Оркестратор и агенты работают только с BaseDataImporter — не знают о
       конкретной платформе.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass
class SourceData:
    """Унифицированный контейнер данных, возвращаемых любым импортёром."""
    git_data:  dict = field(default_factory=dict)   # коммиты, PR, ветки, структура репо
    bpm_data:  dict = field(default_factory=dict)   # задачи, комментарии из BPM
    artifacts: dict = field(default_factory=dict)   # текстовые артефакты для LLM-анализа


class BaseDataImporter(ABC):
    """
    Абстрактная стратегия получения цифровых следов разработчика.

    Конкретные реализации:
        FixtureImporter  — JSON-файлы (синтетика и pre-fetched реальные данные)
        GitHubImporter   — живой GitHub API
        (будущие)        — GitLabImporter, JiraImporter, BitbucketImporter, ...
    """

    # ── Абстрактный контракт (три обязательных метода) ────────────────────────

    @abstractmethod
    async def fetch_commits(
        self,
        subject_id:   str,
        period_start: str,
        period_end:   str,
    ) -> list[dict]:
        """
        Возвращает список коммитов автора за указанный период.

        Каждый коммит содержит как минимум: sha, message, date, files_changed.
        """

    @abstractmethod
    async def fetch_pull_requests(
        self,
        subject_id:   str,
        period_start: str,
        period_end:   str,
    ) -> list[dict]:
        """
        Возвращает список pull/merge-запросов автора и рецензий им полученных.

        Включает тело PR, список ревьюеров и комментарии к code review.
        """

    @abstractmethod
    async def fetch_task_metadata(
        self,
        subject_id:   str,
        period_start: str,
        period_end:   str,
    ) -> list[dict]:
        """
        Возвращает метаданные задач из BPM-системы / трекера задач.

        Включает статус, приоритет, дедлайн, комментарии и время выполнения.
        """

    # ── Шаблонный метод (Template Method) ────────────────────────────────────

    async def fetch(
        self,
        subject_id:   str,
        period_start: str,
        period_end:   str,
    ) -> SourceData:
        """
        Координирует три абстрактных метода и собирает SourceData.

        Конкретные стратегии могут переопределить этот метод, если стандартная
        сборка не подходит (например, при наличии pre-built artifacts).
        """
        commits = await self.fetch_commits(subject_id, period_start, period_end)
        prs     = await self.fetch_pull_requests(subject_id, period_start, period_end)
        tasks   = await self.fetch_task_metadata(subject_id, period_start, period_end)

        git_data = {
            "author_id":     subject_id,
            "period_start":  period_start,
            "period_end":    period_end,
            "commits":       commits,
            "pull_requests": prs,
        }
        bpm_data  = {"tasks": tasks}
        artifacts = self._build_artifacts(prs, tasks)

        return SourceData(git_data=git_data, bpm_data=bpm_data, artifacts=artifacts)

    def _build_artifacts(self, prs: list[dict], tasks: list[dict]) -> dict:
        """Формирует текстовые артефакты для LLM-анализа из PR и задач."""
        return {
            "pr_descriptions": [
                {"pr_id": p.get("id"), "title": p.get("title", ""), "body": p.get("body", "")}
                for p in prs
            ],
            "review_comments_by_author": [],
            "bpm_comments": [
                t.get("description", "") for t in tasks if t.get("description")
            ],
            "readme_content": "",
            "adr_content":    "",
        }


# Псевдоним для обратной совместимости с кодом, использующим старое имя
BaseImporter = BaseDataImporter
