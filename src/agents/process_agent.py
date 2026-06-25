"""
Ag_Proc — агент процессных (Process) компетенций.

Все численные индикаторы вычисляются через ExtractorEngine по
config/extractor_map.json — хардкод отсутствует. Добавление нового
индикатора в эталон требует только записи в extractor_map.json.

Ag_Proc получает bpm_data в отличие от Ag_Hard, поэтому вычисляет
полный набор индикаторов (включая BPM: задачи, дедлайны, статусы).

LLMGateway вызывается для process-специфичных LLM-индикаторов:
crr_critical_issues_ratio, cra_ignored_comments_ratio и аналогичных.
"""

from src.agents.base import Agent
from src.llm.gateway import LLMGateway
from src.collect_data import get_artifacts_for_indicator
from src.extractor_engine import ExtractorEngine, load_extractor_map

# LLM-индикаторы process-блока, которых нет в эталоне
# (зашиты промпты для backward-compat с etalon_full)
_PROC_LLM_INDICATORS: dict[str, str] = {
    "crr_critical_issues_ratio": (
        "Оцени, указывает ли разработчик в ревью на критические проблемы "
        "(безопасность, производительность, архитектура) — не просто стилевые замечания. "
        "Артефакты:\n{artifacts}\n"
        "Ответь JSON: {{\"indicator_id\": \"crr_critical_issues_ratio\", \"score\": bool, "
        "\"confidence\": float, \"reasoning\": str, \"evidence_refs\": []}}"
    ),
    "cra_ignored_comments_ratio_l4": (
        "Проверь, игнорирует ли разработчик замечания ревьюеров в своих PR. "
        "Артефакты:\n{artifacts}\n"
        "Ответь JSON: {{\"indicator_id\": \"cra_ignored_comments_ratio_l4\", \"score\": bool, "
        "\"confidence\": float, \"reasoning\": str, \"evidence_refs\": []}}"
    ),
    "cra_self_review_comments_ratio": (
        "Оставляет ли разработчик self-review комментарии в своих PR? "
        "Артефакты:\n{artifacts}\n"
        "Ответь JSON: {{\"indicator_id\": \"cra_self_review_comments_ratio\", \"score\": bool, "
        "\"confidence\": float, \"reasoning\": str, \"evidence_refs\": []}}"
    ),
}


class Ag_Proc(Agent):
    """Агент процессных компетенций: commits + branches + PR + BPM."""

    def __init__(self, gateway: LLMGateway):
        super().__init__("ag_proc", gateway.mode)
        self.gateway = gateway
        self._specs  = load_extractor_map()

    async def process(
        self,
        git_data:  dict,
        bpm_data:  dict,
        artifacts: dict | None = None,
    ) -> dict:
        """
        Returns:
            dict {indicator_id: value}  (None = нет данных)

        Ag_Proc вычисляет весь набор — включая BPM — и перекрывает
        значения от Ag_Hard в финальном merge (proc overwrites hard).
        """
        author_id = git_data.get("author_id", "DEV-001")

        # ── 1. Все не-LLM индикаторы через ExtractorEngine ───────────────────
        engine     = ExtractorEngine(
            self._specs,
            {"git_data": git_data, "bpm_data": bpm_data, "author_id": author_id},
        )
        indicators = engine.compute_all()

        # ── 2. Process-специфичные LLM-индикаторы ────────────────────────────
        for ind_id, prompt_template in _PROC_LLM_INDICATORS.items():
            arts   = get_artifacts_for_indicator(ind_id, artifacts or {}, git_data)
            result = await self.gateway.analyze(ind_id, prompt_template, arts)
            score      = result.get("score", False)
            confidence = result.get("confidence", 0.5)
            indicators[ind_id] = score if confidence >= 0.4 else None

        return indicators
