"""
Ag_Soft — агент поведенческих (Soft) компетенций.

Все индикаторы блока Soft имеют data_source=llm_analysis.
Агент итерирует по эталону, находит их, формирует промпт и вызывает LLMGateway.
"""

from src.agents.base import Agent
from src.llm.gateway import LLMGateway
from src.collect_data import get_artifacts_for_indicator


class Ag_Soft(Agent):
    """Агент soft-компетенций: LLM-анализ текстовых артефактов."""

    def __init__(self, gateway: LLMGateway):
        super().__init__("ag_soft", gateway.mode)
        self.gateway = gateway

    async def process(self, etalon: dict, artifacts: dict, git_data: dict) -> dict:
        """
        Итерирует по эталону, для каждого llm_analysis-индикатора вызывает gateway.

        Returns:
            dict {indicator_id: bool_score} + отдельный dict llm_details
        """
        indicators:  dict = {}
        llm_details: dict = {}

        seen = set()
        for skill in etalon.get("skills", []):
            for level_data in skill.get("levels", {}).values():
                for ind in level_data.get("indicators", []):
                    if ind.get("data_source") != "llm_analysis":
                        continue
                    ind_id = ind["indicator_id"]
                    if ind_id in seen:
                        continue
                    seen.add(ind_id)

                    artifacts_text = get_artifacts_for_indicator(ind_id, artifacts, git_data)
                    prompt = ind.get("llm_prompt", "").replace("{artifacts}", artifacts_text)

                    result = await self.gateway.analyze(ind_id, prompt, artifacts_text)

                    score      = result.get("score", False)
                    confidence = result.get("confidence", 0.5)
                    # confidence < 0.4 означает «недостаточно артефактов» → None, не False
                    indicators[ind_id] = score if confidence >= 0.4 else None
                    llm_details[ind_id] = {
                        "indicator_id":  ind_id,
                        "score":         score,
                        "confidence":    confidence,
                        "reasoning":     result.get("reasoning", ""),
                        "evidence_refs": result.get("evidence_refs", []),
                        "source":        "openrouter" if self.mode == "llm" else "stub",
                        "artifacts_text": artifacts_text,
                    }

        return indicators, llm_details
