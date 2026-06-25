"""
utils.py — вспомогательные функции для всего пайплайна:
    - загрузка/сохранение JSON
    - создание директорий
    - форматирование времени
"""
import json
import os
from datetime import datetime, timezone
from pathlib import Path


def load_json(path: str) -> dict:
    """Читает JSON-файл; кидает FileNotFoundError, если файл отсутствует."""
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_json(path: str, data) -> None:
    """Сохраняет dict/list в JSON с отступами 2 пробела для читаемости."""
    ensure_dir(os.path.dirname(path))
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"  [OK] Сохранено: {path}")


def ensure_dir(path: str) -> None:
    """Создаёт директорию рекурсивно; не падает, если она уже существует."""
    if path:
        Path(path).mkdir(parents=True, exist_ok=True)


def now_iso() -> str:
    """Текущее UTC-время в формате ISO 8601 (для _meta.generated_at)."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
