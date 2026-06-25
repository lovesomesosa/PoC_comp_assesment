"""Quick end-to-end smoke test для прототипа."""
import sys, json, asyncio
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

from src.extractor_engine import load_extractor_map, ExtractorEngine
from src.evaluate import evaluate_skill
from src.nsi.registry import EtalonRegistry

# ── 1. Загрузка данных ────────────────────────────────────────────────────────
print("=" * 60)
print("1. EXTRACTOR ENGINE")
print("=" * 60)

specs = load_extractor_map()
print(f"  extractor_map: {len(specs)} specs")

git_data = json.loads((ROOT / "data/developers/dubusster/git_data.json").read_text(encoding="utf-8"))
print(f"  git_data: {len(git_data.get('commits', []))} commits, "
      f"{len(git_data.get('pull_requests', []))} PRs, "
      f"{len(git_data.get('branches', []))} branches")

# ── 2. ExtractorEngine ────────────────────────────────────────────────────────
engine  = ExtractorEngine(specs, {"git_data": git_data, "bpm_data": {}, "author_id": "DEV-REAL-001"})
result  = engine.compute_all()

nones   = [k for k, v in result.items() if v is None]
bools_v = [k for k, v in result.items() if isinstance(v, bool)]
nums_v  = [k for k, v in result.items() if isinstance(v, (int, float)) and not isinstance(v, bool)]

print(f"  Computed: total={len(result)}, with_value={len(result)-len(nones)}, None={len(nones)}")
print(f"  Types: bool={len(bools_v)}, numeric={len(nums_v)}")

print("\n  Sample indicator values (dubusster / fastcrud):")
samples = [
    "commit_short_message_ratio",
    "conventional_commit_ratio",
    "py_has_async",
    "pr_has_description_ratio",
    "ci_active",
    "test_coverage_exists",
    "pr_review_comments_median",
    "pr_merge_time_median_h",
]
for k in samples:
    if k in result:
        print(f"    {k:<40} = {result[k]}")

# ── 3. EtalonRegistry ─────────────────────────────────────────────────────────
print()
print("=" * 60)
print("2. ETALON REGISTRY (НСИ)")
print("=" * 60)

reg = EtalonRegistry()
etalons = reg.list_etalons()   # list[EtalonMeta]
print(f"  Found {len(etalons)} etalon(s):")
for meta in etalons:
    etalon_data = reg.get(meta.name)
    skills = len(etalon_data.get("skills", []))
    print(f"    {meta.name}: {skills} skills, grades={meta.grades}")

# ── 4. Evaluate ───────────────────────────────────────────────────────────────
print()
print("=" * 60)
print("3. EVALUATE (грейдирование)")
print("=" * 60)

etalon_name = etalons[0].name if etalons else None
if etalon_name:
    etalon = reg.get(etalon_name)
    # Mock indicators — достаточно для проверки evaluate()
    mock_indicators = {k: v for k, v in result.items() if v is not None}
    mock_indicators.update({
        "ci_coverage_trend_positive": True,
        "code_review_constructive_ratio": 0.8,
        "team_help_frequency": 0.6,
    })

    try:
        skills = etalon.get("skills", [])
        print(f"  etalon: {etalon_name}, {len(skills)} skills")
        ok_count = 0
        for skill in skills[:5]:
            r = evaluate_skill(skill, mock_indicators, "Junior")
            if r:
                ok_count += 1
                score = r.get("skill_score", "?")
                print(f"    [{skill['id']}] score={score:.2f}" if isinstance(score, float) else f"    [{skill['id']}] score={score}")
        print(f"  evaluate_skill: {ok_count}/5 skills returned results")
    except Exception as e:
        print(f"  ERROR in evaluate_skill(): {e}")
        import traceback; traceback.print_exc()
else:
    print("  No etalons found — skipping evaluate")

# ── 5. Orchestrator import ────────────────────────────────────────────────────
print()
print("=" * 60)
print("4. ORCHESTRATOR IMPORT")
print("=" * 60)
try:
    from src.orchestrator import evaluate_all
    print("  evaluate_all: imported OK")
except Exception as e:
    print(f"  ERROR: {e}")

try:
    from src.importers.github import GitHubImporter
    print("  GitHubImporter: imported OK")
except Exception as e:
    print(f"  ERROR: {e}")

try:
    from src.importers.fixture import FixtureImporter
    print("  FixtureImporter: imported OK")
except Exception as e:
    print(f"  ERROR: {e}")


# ── 5. None-диагностика ───────────────────────────────────────────────────────
print()
print("=" * 60)
print("5. NONE-ДИАГНОСТИКА (extractor_engine + dubusster)")
print("=" * 60)
print(f"  Всего None: {len(nones)}")
print("  Первые 15:")
for k in sorted(nones)[:15]:
    print(f"    {k}")

# ── 6. Полный оркестровый прогон (синтетика, rules-mode) ─────────────────────
print()
print("=" * 60)
print("6. ПОЛНЫЙ ОРКЕСТРОВЫЙ ПРОГОН (synthetic, mode=rules)")
print("=" * 60)

try:
    from src.orchestrator import Orchestrator
    from src.importers.fixture import FixtureImporter

    SYNTH_DIR = ROOT / "data" / "synthetic"
    importer  = FixtureImporter(SYNTH_DIR)
    orc       = Orchestrator(mode="rules")

    etalon_data = reg.get("etalon_prototype")
    grade       = "Junior"

    run_result = asyncio.run(
        orc.run(importer, etalon_data, expected_grade=grade, subject_id="DEV-001")
    )

    overall   = run_result.get("overall_score", "?")
    threshold = run_result.get("meets_threshold", "?")
    n_skills  = len(run_result.get("skills", {}))
    n_inds    = len(run_result.get("profile", {}).get("indicators", {}))

    print(f"  overall_score:    {overall}")
    print(f"  meets_threshold:  {threshold}")
    print(f"  skills evaluated: {n_skills}")
    print(f"  total indicators: {n_inds}")
    print()
    print("  Skill scores:")
    for sid, sdata in run_result.get("skills", {}).items():
        score  = sdata.get("skill_score", 0)
        status = sdata.get("status", "?")
        print(f"    {sid:<35} score={score:.2f}  [{status}]")

except Exception as e:
    print(f"  ERROR: {e}")
    import traceback; traceback.print_exc()

print()
print("=" * 60)
print("DONE")
print("=" * 60)
