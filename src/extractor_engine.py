"""
ExtractorEngine — универсальный движок извлечения значений индикаторов.

Читает декларативные спецификации из config/extractor_map.json и вычисляет
значения индикаторов без хардкода в агентах. Добавление нового индикатора
требует только записи в extractor_map.json — правки Python-кода не нужны.

Поддерживаемые типы спецификаций (поле "type"):
    get                    — значение по dot-path с опциональным default
    bool                   — bool(значение по пути)
    compare                — значение op порог → bool
    regex                  — re.search(pattern, строка по пути) → bool
    list_count             — количество элементов списка, прошедших filter
    list_ratio             — list_count / total * multiply (в %, и т.д.)
    list_any               — any(filter(item) for item in list)
    list_median            — statistics.median(field for item in list)
    list_field_sum_median  — median(sum(fields) for item in list)

Dot-path доступ к исходным данным:
    "git.commits"                    → git_data["commits"]
    "git.ast_metrics.type_hints_ratio" → git_data["ast_metrics"]["type_hints_ratio"]
    "git.files.has_framework_dep"    → git_data["files"]["has_framework_dep"]
    "bpm.tasks"                      → bpm_data["tasks"]

Переменные (префикс $):
    "$author_id" → context["author_id"]

Фильтры (поле "filter" или "pre_filter"):
    {"field": "message", "transform": "len", "op": "<", "val": 10}
    {"field": "name",    "op": "regex",    "val": "^(feature|fix)/"}
    {"field": "files_changed", "op": "any_regex", "val": "Dockerfile"}
    [filter1, filter2]   — AND всех условий

Authorship guard (поле "guard"):
    {"commits_touched": ["dockerfile"]} — если автор не касался этих файлов → None
"""

import json
import re
import statistics
from pathlib import Path
from typing import Any

_ROOT = Path(__file__).parent.parent

_STOPLIST = {"fix", "wip", "test", "update", "...", ".", "changes", "minor"}
_CONVENTIONAL_RE = re.compile(
    r"^(feat|fix|chore|refactor|docs|test|ci|perf|build)(\(.+\))?:"
)


def load_extractor_map(path: Path | None = None) -> dict:
    """Загружает config/extractor_map.json."""
    p = path or _ROOT / "config" / "extractor_map.json"
    if not p.exists():
        return {}
    return json.loads(p.read_text(encoding="utf-8"))


class ExtractorEngine:
    """
    Вычисляет значения индикаторов по декларативным спецификациям.

    Пример использования:
        engine = ExtractorEngine(
            load_extractor_map(),
            {"git_data": git_data, "bpm_data": bpm_data, "author_id": "DEV-001"},
        )
        indicators = engine.compute_all()   # {indicator_id: value}
    """

    def __init__(self, specs: dict[str, dict], context: dict):
        self._specs = specs
        self._ctx = {
            "git":       context.get("git_data", {}),
            "bpm":       context.get("bpm_data", {}),
            "author_id": context.get("author_id", ""),
        }

    # ── Публичный API ─────────────────────────────────────────────────────────

    def compute_all(self) -> dict[str, Any]:
        """Возвращает {indicator_id: value_or_None} для всех specs."""
        result: dict[str, Any] = {}
        for ind_id, spec in self._specs.items():
            if ind_id.startswith("_"):      # служебные ключи (_comment и т.п.)
                continue
            try:
                val = self._compute(spec)
                if "guard" in spec and not self._guard_passes(spec["guard"]):
                    val = None
                result[ind_id] = val
            except Exception:
                result[ind_id] = None
        return result

    # ── Dot-path и переменные ─────────────────────────────────────────────────

    def _get(self, path: str, default: Any = None) -> Any:
        obj = self._ctx
        for part in path.split("."):
            if not isinstance(obj, dict):
                return default
            obj = obj.get(part, default)
            if obj is None:
                return default
        return obj

    def _resolve(self, val: Any) -> Any:
        if isinstance(val, str) and val.startswith("$"):
            return self._ctx.get(val[1:])
        return val

    # ── Фильтры ───────────────────────────────────────────────────────────────

    def _filter_matches(self, item: Any, f: dict | list) -> bool:
        if isinstance(f, list):                        # AND всех условий
            return all(self._filter_matches(item, fi) for fi in f)

        field  = f.get("field")
        op     = f["op"]
        val    = self._resolve(f.get("val"))
        negate = f.get("negate", False)

        raw = item.get(field) if (field and isinstance(item, dict)) else item

        transform = f.get("transform")
        if transform == "len":
            raw = len(raw) if raw else 0
        elif transform == "lower":
            raw = (raw or "").lower()
        elif transform == "strip_lower":
            raw = (raw or "").strip().lower()

        result = self._apply_filter_op(op, raw, val)

        return (not result) if negate else result

    def _apply_filter_op(self, op: str, raw: Any, val: Any) -> bool:
        if op == "==":        return raw == val
        if op == "!=":        return raw != val
        if op == ">":         return (raw or 0) > val
        if op == ">=":        return (raw or 0) >= val
        if op == "<":         return (raw or 0) < val
        if op == "<=":        return (raw or 0) <= val
        if op == "in":        return raw in (val or [])
        if op == "not_in":    return raw not in (val or [])
        if op == "contains":  return (val or "") in (raw or "")
        if op == "startswith":return (raw or "").startswith(val or "")
        if op == "is_empty":  return not bool(raw)
        if op == "is_not_empty": return bool(raw)
        if op == "regex":
            return bool(re.search(val, raw or "", re.IGNORECASE))
        if op == "any_regex":                          # raw — список строк
            items = raw if isinstance(raw, list) else [str(raw or "")]
            return any(re.search(val, str(s), re.IGNORECASE) for s in items)
        if op == "any_in":                             # любая из val в raw
            return any(v in (raw or "") for v in (val or []))
        if op == "stoplist":
            return (raw or "").strip().lower() in _STOPLIST
        if op == "conventional":
            return bool(_CONVENTIONAL_RE.match(raw or ""))
        return False

    # ── Authorship guard ──────────────────────────────────────────────────────

    def _guard_passes(self, guard: dict) -> bool:
        """False → индикатор = None (автор не касался этих файлов)."""
        required = guard.get("commits_touched", [])
        if not required:
            return True
        commits   = self._get("git.commits", []) or []
        all_files = " ".join(
            f.lower() for c in commits for f in c.get("files_changed", [])
        )
        return any(p.lower() in all_files for p in required)

    # ── Вычисление ────────────────────────────────────────────────────────────

    def _pre_filter(self, lst: list, spec: dict) -> list:
        pre_f = spec.get("pre_filter")
        return [item for item in lst if self._filter_matches(item, pre_f)] if pre_f else lst

    def _compute(self, spec: dict) -> Any:
        t = spec["type"]

        if t == "get":
            return self._get(spec["path"], spec.get("default"))

        if t == "bool":
            return bool(self._get(spec["path"], spec.get("default", False)))

        if t == "compare":
            raw = self._get(spec["path"], spec.get("default", 0))
            return self._compare(raw, spec["op"], spec["val"])

        if t == "regex":
            content = self._get(spec["path"], "") or ""
            flags   = re.IGNORECASE if "IGNORECASE" in spec.get("flags", "") else 0
            return bool(re.search(spec["pattern"], content, flags))

        if t == "list_count":
            lst = self._pre_filter(self._get(spec["path"], []) or [], spec)
            f   = spec.get("filter")
            return sum(1 for item in lst if self._filter_matches(item, f)) if f else len(lst)

        if t == "list_ratio":
            lst = self._pre_filter(self._get(spec["path"], []) or [], spec)
            if not lst:
                return spec.get("default", 0.0)
            f   = spec.get("filter")
            cnt = sum(1 for item in lst if self._filter_matches(item, f)) if f else len(lst)
            return round(cnt / len(lst) * spec.get("multiply", 1), spec.get("round", 2))

        if t == "list_any":
            lst = self._pre_filter(self._get(spec["path"], []) or [], spec)
            f   = spec.get("filter")
            return any(self._filter_matches(item, f) for item in lst) if (f and lst) else bool(lst)

        if t == "list_median":
            lst   = self._pre_filter(self._get(spec["path"], []) or [], spec)
            field = spec.get("field")
            if not lst:
                return spec.get("default", 0)
            vals = [
                item.get(field, 0) if (field and isinstance(item, dict)) else item
                for item in lst
            ]
            vals = [v for v in vals if v is not None]
            return statistics.median(vals) if vals else spec.get("default", 0)

        if t == "list_field_sum_median":
            lst    = self._pre_filter(self._get(spec["path"], []) or [], spec)
            fields = spec.get("fields", [])
            if not lst:
                return spec.get("default", 0)
            vals = [sum(item.get(f, 0) for f in fields) for item in lst]
            return statistics.median(vals) if vals else spec.get("default", 0)

        return None

    @staticmethod
    def _compare(val: Any, op: str, threshold: Any) -> bool:
        try:
            a, t = float(val), float(threshold)
        except (TypeError, ValueError):
            return val == threshold
        if op in ("==", "="):   return a == t
        if op in (">=", "≥"):  return a >= t
        if op in ("<=", "≤"):  return a <= t
        if op == ">":           return a > t
        if op == "<":           return a < t
        return False
