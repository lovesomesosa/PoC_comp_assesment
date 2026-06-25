"""Агент, собирающий все индикаторы в единый профиль."""

from .base import Agent


class ProfilingAgent(Agent):
    def __init__(self, mode: str = "rules"):
        super().__init__("profiling_agent", mode)

    async def process(self, input_data: dict) -> dict:
        """Объединяет индикаторы из разных источников в профиль."""
        auto_indicators = input_data.get("auto_indicators", {})
        llm_indicators = input_data.get("llm_indicators", {})
        hr_indicators = input_data.get("hr_indicators", {})

        all_indicators = {}
        all_indicators.update(auto_indicators)
        all_indicators.update(llm_indicators)
        all_indicators.update(hr_indicators)

        return {
            "agent_name": self.name,
            "profile": {
                "indicators": all_indicators,
                "profile_generated_at": input_data.get("timestamp", "")
            },
            "mode": self.mode,
        }