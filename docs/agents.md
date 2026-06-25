# ИИ-агенты системы

Система реализует агентно-ориентированную архитектуру. Каждый агент специализируется на одной задаче.

## 1. MetricExtractor
- **Назначение:** извлечение количественных метрик из Git, BPM, HR.
- **Вход:** `git_data.json`, `bpm_data.json`, `hr_data.json`.
- **Выход:** словарь индикаторов (например, `commit_short_message_ratio`, `pr_median_lines_changed`).
- **Режимы:** только rules (детерминированные расчёты).

## 2. TextAnalyzer
- **Назначение:** анализ текстовых артефактов (PR-описания, комментарии, документация).
- **Вход:** `indicator_id`, `prompt` (с шаблоном), `artifacts_text`.
- **Выход:** `score`, `confidence`, `reasoning`, `evidence_refs`.
- **Режимы:** rules (заглушка) или llm (вызов OpenRouter).

## 3. ProfilingAgent
- **Назначение:** сбор всех индикаторов в единый профиль.
- **Вход:** `auto_indicators`, `llm_indicators`, `hr_indicators`.
- **Выход:** `profile` (словарь `indicator_id -> value`).

## 4. MatchingAgent
- **Назначение:** сравнение профиля с эталоном, расчёт skill_score и интегрального балла.
- **Вход:** эталон, профиль, ожидаемый грейд.
- **Выход:** `overall_score`, `skills` (детали по каждому навыку), `meets_threshold`.

## Взаимодействие

Оркестратор запускает агентов последовательно:
1. MetricExtractor
2. TextAnalyzer (параллельно для каждого LLM-индикатора)
3. ProfilingAgent
4. MatchingAgent

Все результаты сохраняются в БД для аудита.