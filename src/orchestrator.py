"""
Orchestrator — координирует агентный пайплайн оценки компетенций.

Порядок выполнения:
    1. Получение данных через BaseImporter (FixtureImporter / GitHubImporter)
    2. Ag_Hard  → hard-индикаторы (git_files + git_ast + LLM для arch/oop)
    3. Ag_Proc  → process-индикаторы (commits + PR + BPM + LLM для review)
    4. Ag_Soft  → soft-индикаторы (LLM по всем llm_analysis-индикаторам эталона)
    5. evaluate_all() → overall_score + детализация по 29 компетенциям
"""

import asyncio
from datetime import datetime, timezone

from src.llm.gateway import LLMGateway
from src.agents.hard_agent import Ag_Hard
from src.agents.process_agent import Ag_Proc
from src.agents.soft_agent import Ag_Soft
from src.importers.base import BaseImporter
from src.evaluate import evaluate_skill


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


_DEFAULT_WEIGHTS = {"hard": 1.0, "process": 1.0, "soft": 1.0}


def evaluate_all(
    etalon: dict,
    indicators: dict,
    grade: str,
    weights: dict[str, float] | None = None,
) -> dict:
    """
    Вычисляет skill_score для каждой компетенции и взвешенный overall_score.

    weights — веса блоков {"hard": float, "process": float, "soft": float}.
    Формула: overall = Σ(block_avg * w_block) / Σ(w_block)
    При равных весах совпадает с простым средним по всем навыкам.
    """
    w = {**_DEFAULT_WEIGHTS, **(weights or {})}

    skills_result: dict[str, dict] = {}
    for skill in etalon["skills"]:
        sid    = skill["id"]
        result = evaluate_skill(skill, indicators, grade)
        if result is not None:
            skills_result[sid] = result

    # Группируем scorable-навыки по типу блока
    by_type: dict[str, list[float]] = {}
    for s in skills_result.values():
        if s["status"] != "low_data":
            by_type.setdefault(s["type"], []).append(s["skill_score"])

    # Взвешенное среднее по блокам
    weighted_sum  = 0.0
    total_weight  = 0.0
    block_scores: dict[str, float] = {}
    for block_type, scores in by_type.items():
        block_avg = sum(scores) / len(scores)
        block_scores[block_type] = round(block_avg * 100, 2)
        wt = w.get(block_type, 1.0)
        weighted_sum += block_avg * wt
        total_weight += wt

    overall = round(weighted_sum / total_weight * 100, 2) if total_weight > 0 else 0.0

    return {
        "overall_score":   overall,
        "meets_threshold": 0.7,
        "skills":          skills_result,
        "block_scores":    block_scores,
        "weights_used":    w,
    }


class Orchestrator:
    def __init__(self, mode: str = "rules"):
        self.mode    = mode
        self.gateway = LLMGateway(mode)
        self.hard    = Ag_Hard(self.gateway)
        self.proc    = Ag_Proc(self.gateway)
        self.soft    = Ag_Soft(self.gateway)

    async def run(
        self,
        importer: BaseImporter,
        etalon: dict,
        expected_grade: str,
        subject_id: str = "DEV-001",
        period_start: str = "",
        period_end: str = "",
        weights: dict[str, float] | None = None,
    ) -> dict:
        """
        Полный цикл оценки: импорт → три агента → оценка.

        Args:
            importer:       источник данных (FixtureImporter или GitHubImporter)
            etalon:         эталонный профиль компетенций
            expected_grade: грейд оцениваемого (Junior/Middle/Senior/Lead)
            subject_id:     идентификатор разработчика
            period_start:   начало периода (YYYY-MM-DD)
            period_end:     конец периода (YYYY-MM-DD)

        Returns:
            dict с overall_score, skills, profile.indicators, llm_details
        """
        # 1. Получаем данные
        data = await importer.fetch(subject_id, period_start, period_end)
        git_data  = data.git_data
        bpm_data  = data.bpm_data
        artifacts = data.artifacts

        print(f"[Orchestrator] Данные: {len(git_data.get('commits', []))} коммитов, "
              f"{len(git_data.get('pull_requests', []))} PR, "
              f"{len(bpm_data.get('tasks', []))} задач")

        # 2–4. Параллельный запуск всех трёх агентов
        print(f"[Orchestrator] Ag_Hard | Ag_Proc | Ag_Soft (mode={self.mode}, параллельно)...")
        (hard_inds, proc_inds, (soft_inds, llm_details)) = await asyncio.gather(
            self.hard.process(git_data, artifacts),
            self.proc.process(git_data, bpm_data, artifacts),
            self.soft.process(etalon, artifacts, git_data),
        )

        # 5. Объединяем: proc перезаписывает hard для shared-индикаторов (oop_refactoring_commits)
        all_indicators = {**hard_inds, **proc_inds, **soft_inds}

        print(f"[Orchestrator] Всего индикаторов: {len(all_indicators)}")

        # 6. Оценка
        print(f"[Orchestrator] Оценка (грейд: {expected_grade}, веса: {weights or 'равные'})...")
        result = evaluate_all(etalon, all_indicators, expected_grade, weights=weights)

        return {
            **result,
            "profile": {
                "indicators": all_indicators,
                "git_meta": {
                    "author_id":    git_data.get("author_id", "DEV-001"),
                    "author_name":  git_data.get("author_name", "Разработчик"),
                    "period_start": git_data.get("period_start", ""),
                    "period_end":   git_data.get("period_end", ""),
                },
            },
            "llm_details": llm_details,
        }
