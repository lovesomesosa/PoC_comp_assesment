"""Базовый класс для всех ИИ-агентов."""

from abc import ABC, abstractmethod


class Agent(ABC):
    """Абстрактный агент с поддержкой режимов rules/llm."""

    def __init__(self, name: str, mode: str = "rules"):
        self.name = name
        self.mode = mode  # "rules" или "llm"

    @abstractmethod
    async def process(self, input_data: dict) -> dict:
        """Обработка входных данных, возврат структурированного результата."""
        pass