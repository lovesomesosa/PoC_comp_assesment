"""Агенты агентного пайплайна системы оценки компетенций."""

from src.agents.base import Agent
from src.agents.hard_agent import Ag_Hard
from src.agents.process_agent import Ag_Proc
from src.agents.soft_agent import Ag_Soft

# Старые агенты оставлены для обратной совместимости со скриптовым пайплайном (main.py legacy-режим)
from src.agents.metric_extractor import MetricExtractor
from src.agents.text_analyzer import TextAnalyzer
from src.agents.profiling_agent import ProfilingAgent
from src.agents.matching_agent import MatchingAgent

__all__ = [
    "Agent",
    "Ag_Hard", "Ag_Proc", "Ag_Soft",
    "MetricExtractor", "TextAnalyzer", "ProfilingAgent", "MatchingAgent",
]
