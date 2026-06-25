# -*- coding: utf-8 -*-
from pydantic_settings import BaseSettings
from pydantic import field_validator
import os


class Settings(BaseSettings):
    # Режим пайплайна: "llm" | "rules" | "legacy"
    #   llm    → python main.py --use-agents --mode llm    (LLM через OpenRouter)
    #   rules  → python main.py --use-agents --mode rules  (без LLM, быстро)
    #   legacy → python main.py                            (старый скриптовый пайплайн)
    AGENT_MODE: str = "llm"

    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@db:5432/assessment_db"
    SECRET_KEY: str = "change-me-to-a-long-random-secret-at-least-32-chars"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    PROJECT_ROOT: str = os.path.join(os.path.dirname(__file__), "..", "..", "..")

    OPENROUTER_API_KEY: str = ""
    OPENROUTER_MODEL: str = "openai/gpt-3.5-turbo"

    GITHUB_TOKEN: str = ""  # Personal Access Token для github_importer

    REDIS_URL: str = "redis://localhost:6379/0"  # URL брокера; /0 — БД Redis #0

    model_config = {"env_file": ".env", "extra": "ignore"}

    @field_validator("PROJECT_ROOT")
    @classmethod
    def resolve_project_root(cls, v: str) -> str:
        return os.path.realpath(v)


settings = Settings()
