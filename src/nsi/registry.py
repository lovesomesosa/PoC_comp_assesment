"""
EtalonRegistry — реестр эталонных моделей компетенций (НСИ).

Назначение:
    Хранит перечень доступных эталонных моделей и загружает их по имени.
    Эталон — JSON-файл в директории config/, описывающий компетенции, уровни
    и индикаторы для конкретной специализации / версии методики.

Структура метаданных эталона (поле "meta" в JSON):
    {
        "name":        "etalon_full",         # уникальный идентификатор
        "display_name": "Полный эталон v1",   # название для UI
        "version":     "1.0",
        "description": "...",
        "grades":      ["Junior", "Middle", "Senior", "Lead"],
        "skill_count": 29
    }

    Если поле "meta" отсутствует, реестр формирует заглушку на основе имени файла.

Использование:
    registry = EtalonRegistry()
    registry.list_etalons()          # список всех доступных эталонов
    etalon = registry.get("etalon_full")   # загрузить конкретный эталон
"""

import json
from pathlib import Path
from dataclasses import dataclass, field


# Директория с эталонными моделями (config/ относительно корня проекта)
_CONFIG_DIR = Path(__file__).parent.parent.parent / "config"


@dataclass
class EtalonMeta:
    """Метаданные эталонной модели."""
    name:         str
    display_name: str
    version:      str
    description:  str
    grades:       list[str]
    skill_count:  int
    file_path:    Path


class EtalonRegistry:
    """
    Реестр эталонных моделей компетенций.

    Сканирует директорию config/ при инициализации и строит индекс доступных
    эталонов. Каждый JSON-файл с префиксом etalon_ считается эталонной моделью.
    """

    def __init__(self, config_dir: Path | str | None = None):
        self._config_dir = Path(config_dir) if config_dir else _CONFIG_DIR
        self._index: dict[str, EtalonMeta] = {}
        self._cache: dict[str, dict] = {}
        self._scan()

    # ── Инициализация ─────────────────────────────────────────────────────────

    def _scan(self) -> None:
        """Сканирует config_dir, регистрирует все etalon_*.json файлы."""
        for path in sorted(self._config_dir.glob("etalon_*.json")):
            try:
                with path.open(encoding="utf-8") as f:
                    data = json.load(f)
            except (json.JSONDecodeError, OSError):
                continue

            # Поддерживаем оба варианта: "meta" и "_meta"
            raw_meta = data.get("meta") or data.get("_meta", {})
            name = raw_meta.get("name") or path.stem

            meta = EtalonMeta(
                name=name,
                display_name=raw_meta.get("display_name", name),
                version=raw_meta.get("version", "1.0"),
                description=raw_meta.get("description", ""),
                grades=raw_meta.get("grades", ["Junior", "Middle", "Senior", "Lead"]),
                skill_count=len(data.get("skills", [])),
                file_path=path,
            )
            self._index[name] = meta

    # ── Публичный API ──────────────────────────────────────────────────────────

    def list_etalons(self) -> list[EtalonMeta]:
        """Возвращает список метаданных всех зарегистрированных эталонов."""
        return list(self._index.values())

    def get(self, name: str) -> dict:
        """
        Загружает и возвращает эталон по имени.

        Args:
            name: уникальный идентификатор эталона (например, "etalon_full")

        Raises:
            KeyError: если эталон с таким именем не зарегистрирован
        """
        if name not in self._index:
            available = ", ".join(self._index) or "(нет доступных эталонов)"
            raise KeyError(f"Эталон '{name}' не найден. Доступны: {available}")

        if name not in self._cache:
            with self._index[name].file_path.open(encoding="utf-8") as f:
                self._cache[name] = json.load(f)

        return self._cache[name]

    def get_meta(self, name: str) -> EtalonMeta:
        """Возвращает метаданные эталона без полной загрузки данных."""
        if name not in self._index:
            raise KeyError(f"Эталон '{name}' не найден.")
        return self._index[name]

    def names(self) -> list[str]:
        """Список имён всех зарегистрированных эталонов."""
        return list(self._index.keys())

    def __repr__(self) -> str:
        return f"EtalonRegistry(config_dir={self._config_dir}, etalons={self.names()})"
