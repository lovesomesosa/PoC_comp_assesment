"""Агент для сравнения профиля с эталоном и расчёта оценок."""

from .base import Agent
from src.evaluate import evaluate_skill, MEETS_THRESHOLD
import statistics


class MatchingAgent(Agent):
    def __init__(self, mode: str = "rules"):
        super().__init__("matching_agent", mode)

    async def process(self, input_data: dict) -> dict:
        etalon = input_data["etalon"]
        indicators = input_data["profile"]["indicators"]
        grade = input_data["expected_grade"]

        skills_result = {}
        for skill in etalon["skills"]:
            sid = skill["id"]
            result = evaluate_skill(skill, indicators, grade)
            if result is not None:
                skills_result[sid] = result

        if skills_result:
            avg = sum(s["skill_score"] for s in skills_result.values()) / len(skills_result)
            overall_score = round(avg * 100, 2)
        else:
            overall_score = 0.0

        return {
            "agent_name": self.name,
            "overall_score": overall_score,
            "skills": skills_result,
            "meets_threshold": MEETS_THRESHOLD,
            "mode": self.mode,
        }