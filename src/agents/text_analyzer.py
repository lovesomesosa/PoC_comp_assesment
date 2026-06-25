"""Агент для анализа текстовых артефактов с использованием LLM (или правил)."""

from .base import Agent
from src.llm_client import call_llm


class TextAnalyzer(Agent):
    def __init__(self, mode: str = "rules"):
        super().__init__("text_analyzer", mode)

    async def process(self, input_data: dict) -> dict:
        """
        Ожидает:
            indicator_id: str
            prompt: str (с плейсхолдером {artifacts})
            artifacts_text: str (подставленное значение)
            artifacts_raw: dict (опционально, для правил)
        """
        ind_id = input_data["indicator_id"]
        prompt = input_data.get("prompt", "")
        artifacts_text = input_data.get("artifacts_text", "")
        full_prompt = prompt.replace("{artifacts}", artifacts_text)

        if self.mode == "llm":
            result = call_llm(ind_id, full_prompt)
        else:
            # В режиме правил используем заглушку (можно заменить на простые эвристики)
            from src.llm_client import _llm_stub
            result = _llm_stub(ind_id)

        return {
            "agent_name": self.name,
            "indicator_id": ind_id,
            "score": result.get("score", False),
            "confidence": result.get("confidence", 0.5),
            "reasoning": result.get("reasoning", ""),
            "evidence_refs": result.get("evidence_refs", []),
            "mode": self.mode,
        }