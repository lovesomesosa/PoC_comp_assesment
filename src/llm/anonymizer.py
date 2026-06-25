"""
Модуль анонимизации данных (NFR-5).

Перед передачей текстовых артефактов во внешние LLM-сервисы все
персональные и коммерчески чувствительные сущности заменяются
нумерованными токенами трёх категорий:

    [PERSON_<n>] — email-адреса, ФИО сотрудников, GitHub-логины
    [ENTITY_<n>] — IP-адреса серверов, URL внутренних ресурсов
    [ID_<n>]     — токены доступа, номера задач, хэши коммитов

Одинаковые исходные значения получают один и тот же токен (дедупликация).
Функция restore() выполняет обратную подстановку на стороне доверенного
контура (Streamlit UI) по сохранённому entity_map.
"""

import re


# ── Паттерны по категориям ───────────────────────────────────────────────────

# PERSON: персональные данные
_PERSON_PATTERNS: list[re.Pattern] = [
    re.compile(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+"),
    # email-адрес
    re.compile(r"\b[A-Z][a-z]{1,20}\s[A-Z][a-z]{1,25}\b"),
    # ФИО в формате «Иванов Алексей» / «Ivan Petrov» (две заглавные)
    re.compile(r"(?<![a-zA-Z0-9])@[a-zA-Z0-9_-]{2,40}\b"),
    # @github-логин в тексте PR/комментария
]

# ENTITY: коммерческие и сетевые сущности
_ENTITY_PATTERNS: list[re.Pattern] = [
    re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b"),
    # IPv4-адрес
    re.compile(r"https?://\S+"),
    # URL (http/https)
]

# ID: технические идентификаторы
_ID_PATTERNS: list[re.Pattern] = [
    re.compile(r"(?:token|key|secret|password)\s*[=:]\s*\S+", re.IGNORECASE),
    # учётные данные вида token=abc123
    re.compile(r"\b[A-Z]{2,10}-\d+\b"),
    # номер задачи в трекере (PROJ-123, DEV-42)
    re.compile(r"\b[0-9a-f]{40}\b"),
    # полный SHA-1 хэш коммита (40 hex-символов)
]

_CATEGORIES: list[tuple[list[re.Pattern], str]] = [
    (_PERSON_PATTERNS, "PERSON"),
    (_ENTITY_PATTERNS, "ENTITY"),
    (_ID_PATTERNS,     "ID"),
]


# ── Публичный API ─────────────────────────────────────────────────────────────

def mask(text: str) -> tuple[str, dict[str, str]]:
    """
    Заменяет чувствительные сущности нумерованными токенами.

    Одинаковые значения получают один токен (дедупликация через reverse_map).

    Returns:
        masked_text: текст с токенами вида [PERSON_1], [ENTITY_2], [ID_1]
        entity_map:  словарь {token_key → original_value} для restore()
    """
    entity_map:  dict[str, str] = {}
    reverse_map: dict[str, str] = {}          # original → token_key
    counters:    dict[str, int] = {"PERSON": 0, "ENTITY": 0, "ID": 0}

    for patterns, prefix in _CATEGORIES:
        for pattern in patterns:
            def _replacer(m: re.Match, _prefix: str = prefix) -> str:
                original = m.group(0)
                if original in reverse_map:
                    return f"[{reverse_map[original]}]"
                counters[_prefix] += 1
                token_key = f"{_prefix}_{counters[_prefix]}"
                entity_map[token_key]  = original
                reverse_map[original]  = token_key
                return f"[{token_key}]"

            text = pattern.sub(_replacer, text)

    return text, entity_map


def restore(masked_text: str, entity_map: dict[str, str]) -> str:
    """
    Восстанавливает оригинальные значения из нумерованных токенов.

    Выполняется на стороне доверенного контура (Streamlit UI) —
    LLM-сервис никогда не получает entity_map.
    """
    for token_key, original in entity_map.items():
        masked_text = masked_text.replace(f"[{token_key}]", original)
    return masked_text
