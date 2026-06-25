"""
Ag_Hard — агент технических (Hard) компетенций.

Все численные индикаторы вычисляются через ExtractorEngine по
config/extractor_map.json — хардкод отсутствует. Добавление нового
индикатора в эталон требует только записи в extractor_map.json.

LLMGateway вызывается для индикаторов с data_source='llm_analysis'
из блока hard: промпт берётся из эталона (как в Ag_Soft).
"""

from src.agents.base import Agent
from src.llm.gateway import LLMGateway
from src.collect_data import get_artifacts_for_indicator
from src.extractor_engine import ExtractorEngine, load_extractor_map

_HARD_LLM_SOURCES = {"llm_analysis"}


class Ag_Hard(Agent):
    """Агент технических компетенций: git_files + git_ast + LLM."""

    def __init__(self, gateway: LLMGateway):
        super().__init__("ag_hard", gateway.mode)
        self.gateway = gateway
        self._specs  = load_extractor_map()

    async def process(
        self,
        git_data:  dict,
        artifacts: dict | None = None,
        etalon:    dict | None = None,
    ) -> dict:
        """
        Returns:
            dict {indicator_id: value}  (None = нет данных в источнике)
        """
        author_id = git_data.get("author_id", "DEV-001")

        # ── 1. Все не-LLM индикаторы через декларативный движок ──────────────
        engine     = ExtractorEngine(
            self._specs,
            {"git_data": git_data, "bpm_data": {}, "author_id": author_id},
        )
        indicators = engine.compute_all()

        # ── 2. LLM-индикаторы hard-блока из эталона ──────────────────────────
        #   Ag_Soft обрабатывает ВСЕ llm_analysis-индикаторы глобально,
        #   поэтому здесь мы только страхуем hard-специфичные случаи,
        #   когда эталон передан явно (необязательный режим).
        if etalon and artifacts:
            seen: set[str] = set()
            for skill in etalon.get("skills", []):
                if skill.get("type") != "hard":
                    continue
                for lvl_data in skill.get("levels", {}).values():
                    for ind in lvl_data.get("indicators", []):
                        if ind.get("data_source") not in _HARD_LLM_SOURCES:
                            continue
                        ind_id = ind["indicator_id"]
                        if ind_id in seen or ind_id in indicators:
                            continue
                        seen.add(ind_id)
                        prompt = ind.get("llm_prompt", "")
                        arts   = get_artifacts_for_indicator(ind_id, artifacts, git_data)
                        result = await self.gateway.analyze(ind_id, prompt, arts)
                        score      = result.get("score", False)
                        confidence = result.get("confidence", 0.5)
                        indicators[ind_id] = score if confidence >= 0.4 else None

        return indicators
