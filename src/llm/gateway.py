"""
LLMGateway — единая точка входа для всех LLM-вызовов в системе.

Используется агентами Ag_Hard, Ag_Proc, Ag_Soft через инжекцию зависимости.
В режиме 'rules' возвращает детерминированную заглушку без HTTP-запроса.
В режиме 'llm' маскирует PII (через AnonymizationModule), формирует промпт
и вызывает OpenRouter API. Entity map сохраняется в результате для обратной
подстановки на стороне Streamlit UI.
"""

from src.llm import anonymizer
from src.llm_client import call_llm, _llm_stub


class LLMGateway:
    def __init__(self, mode: str = "rules"):
        if mode not in ("rules", "llm"):
            raise ValueError(f"mode должен быть 'rules' или 'llm', получено: {mode!r}")
        self.mode = mode

    async def analyze(self, indicator_id: str, prompt: str, artifacts_text: str = "") -> dict:
        """
        Анализирует артефакты и возвращает оценку индикатора.

        В режиме 'llm' перед отправкой в LLM весь текст артефактов
        проходит через AnonymizationModule (anonymizer.mask), который
        заменяет PII на нумерованные токены [PERSON_<n>], [ENTITY_<n>], [ID_<n>].
        Entity map (маппинг токен → оригинал) возвращается в результате
        для обратной подстановки в отчётах.

        Returns:
            dict с полями:
                score        (bool)   — выполнен ли индикатор
                confidence   (float)  — уверенность модели [0.0, 1.0]
                reasoning    (str)    — объяснение решения
                evidence_refs (list)  — ссылки на фрагменты текста
                entity_map   (dict)   — {token_key: original_value} для restore()
                source       (str)    — 'openrouter' | 'stub'
        """
        if self.mode == "rules":
            result = _llm_stub(indicator_id)
            result["entity_map"] = {}
            return result

        masked_artifacts, entity_map = anonymizer.mask(artifacts_text)
        full_prompt = prompt.replace("{artifacts}", masked_artifacts)
        result = call_llm(indicator_id, full_prompt)
        result["entity_map"] = entity_map
        return result
