"""
llm_client.py — клиент для вызова LLM через OpenRouter.
"""

import json
import os
import re
import requests

OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1/chat/completions"
HTTP_REFERER = "http://localhost"
DEFAULT_MODEL = "nvidia/nemotron-3-super-120b-a12b:free"

_STUB_RESULTS = {
    "py_code_quality_l2": (True, 0.85, "Код структурирован.", ["PR#142"]),
    "py_arch_pr_comments_quality": (False, 0.62, "Нет архитектурных обсуждений.", ["PR#138"]),
    "docker_best_practices_review": (True, 0.92, "Dockerfile в порядке.", ["Dockerfile"]),
    "git_commit_message_quality": (True, 0.80, "Хорошие коммиты.", ["commit"]),
    "git_review_comment_depth": (True, 0.76, "Комментарии содержательны.", ["PR#138"]),
    "commit_atomicity_llm": (True, 0.84, "Атомарность.", ["commit"]),
    "commit_message_changelog_ready": (True, 0.81, "Changelog возможен.", ["commit"]),
    "pr_description_quality_l2": (True, 0.79, "Понятные PR.", ["PR#142"]),
    "pr_description_structured": (False, 0.64, "Структура неполная.", ["PR#145"]),
    "CM-J-llm": (True, 0.82, "Коммуникация понятна.", ["PR#142"]),
    "CM-M-llm": (True, 0.73, "Документация хорошая.", ["README.md"]),
    "CP-J-llm": (True, 0.81, "Коллаборация.", ["PR#152"]),
    "CP-M-llm": (False, 0.63, "Смежные команды не уведомлены.", ["PR#152"]),
}

def _llm_stub(indicator_id: str) -> dict:
    if indicator_id in _STUB_RESULTS:
        score, confidence, reasoning, refs = _STUB_RESULTS[indicator_id]
    else:
        score, confidence, reasoning, refs = True, 0.70, "Заглушка: принято по умолчанию.", []
    return {
        "indicator_id": indicator_id,
        "score": score,
        "confidence": confidence,
        "reasoning": reasoning,
        "evidence_refs": refs,
        "source": "stub",
    }

def _extract_all_json(text: str):
    """Извлекает все JSON-объекты из текста."""
    jsons = []
    i = 0
    while i < len(text):
        start = text.find('{', i)
        if start == -1:
            break
        depth = 0
        for j in range(start, len(text)):
            if text[j] == '{':
                depth += 1
            elif text[j] == '}':
                depth -= 1
                if depth == 0:
                    end = j + 1
                    try:
                        obj = json.loads(text[start:end])
                        jsons.append(obj)
                    except:
                        pass
                    i = end
                    break
        else:
            break
    return jsons

def _aggregate_responses(indicator_id: str, jsons: list) -> dict:
    """Агрегирует несколько JSON-ответов в один.
    Правило: общий score = True ТОЛЬКО если все партикулярные score == True.
    """
    if not jsons:
        return None
    scores = [j.get('score', False) for j in jsons if 'score' in j]
    if not scores:
        return None
    overall_score = all(scores)
    # Уверенность: средняя
    confs = [j.get('confidence', 0.5) for j in jsons if 'confidence' in j]
    avg_confidence = sum(confs) / len(confs) if confs else 0.5
    # Объединяем reasoning
    reasoning_parts = [j.get('reasoning', '') for j in jsons if 'reasoning' in j]
    reasoning = '; '.join(reasoning_parts) if reasoning_parts else f"Агрегировано из {len(jsons)} частей."
    # Объединяем evidence_refs
    all_refs = []
    for j in jsons:
        refs = j.get('evidence_refs', [])
        if isinstance(refs, list):
            all_refs.extend(refs)
        elif isinstance(refs, str):
            all_refs.append(refs)
    evidence_refs = list(set(all_refs))
    return {
        "indicator_id": indicator_id,
        "score": overall_score,
        "confidence": round(avg_confidence, 2),
        "reasoning": reasoning,
        "evidence_refs": evidence_refs,
        "source": "openrouter",
    }

def call_llm(indicator_id: str, prompt: str) -> dict:
    api_key = os.environ.get("OPENROUTER_API_KEY") or os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print(f"    [STUB] {indicator_id}: klyuch ne zadan -> zagluшka")
        return _llm_stub(indicator_id)

    safe_prompt = re.sub(r'[\x00-\x1f\x7f]', '', prompt)
    model = os.environ.get("OPENROUTER_MODEL", DEFAULT_MODEL)
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": HTTP_REFERER,
    }
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": (
                "You are a code analysis assistant. "
                "Always respond with ONLY a valid JSON object, no extra text. "
                "Required fields: indicator_id (string), score (boolean), "
                "confidence (float 0.0-1.0), reasoning (string), evidence_refs (array of strings)."
            )},
            {"role": "user", "content": safe_prompt},
        ],
        "temperature": 0.1,
    }
    try:
        print(f"    [LLM]  {indicator_id}: вызов OpenRouter через {model}...")
        response = requests.post(OPENROUTER_BASE_URL, headers=headers, json=payload, timeout=30)
        response.raise_for_status()
        data = response.json()
        raw = data["choices"][0]["message"]["content"]
        jsons = _extract_all_json(raw)
        if not jsons:
            raise ValueError("Не удалось извлечь ни одного JSON")
        if len(jsons) == 1:
            result = jsons[0]
        else:
            result = _aggregate_responses(indicator_id, jsons)
        if result is None or "score" not in result or "indicator_id" not in result:
            raise ValueError("Ответ LLM не содержит обязательных полей")
        result["source"] = "openrouter"
        return result
    except Exception as e:
        print(f"    [WARN] LLM ошибка для {indicator_id}: {e}. Используем заглушку.")
        return _llm_stub(indicator_id)