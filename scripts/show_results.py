"""Print evaluation results summary."""
import json
from pathlib import Path

ROOT = Path(__file__).parent.parent
result = json.loads((ROOT / "data/actual_profiles/evaluation_result.json").read_text(encoding="utf-8"))

print("=== evaluation_result.json ===")
print(f"overall_score: {result['overall_score']}")
print(f"grade:         {result.get('expected_grade', '?')}")
print()

for sid, s in result.get("skills", {}).items():
    filled = round(s["skill_score"] * 10)
    bar    = "#" * filled + "." * (10 - filled)
    met    = s.get("met_expected", "?")
    total  = s.get("total_expected", "?")
    print(f"  {sid:<35} [{bar}] {s['skill_score']:.2f}  met={met}/{total}  {s['status']}")

print()
# Also show report line count
rpt = ROOT / "data/reports/report.md"
if rpt.exists():
    lines = rpt.read_text(encoding="utf-8").splitlines()
    print(f"report.md: {len(lines)} lines")
