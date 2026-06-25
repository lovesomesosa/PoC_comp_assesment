"""Show LLM confidence values for soft skills."""
import json
from pathlib import Path

ROOT = Path(__file__).parent.parent
profile = json.loads((ROOT / "data/actual_profiles/employee_profile.json").read_text(encoding="utf-8"))
details = profile.get("llm_details", {})

soft_ids = [k for k in details if k.startswith(("CP-", "CM-", "DM-", "LPD-", "CI-", "LM-"))]
print(f"Soft LLM indicators: {len(soft_ids)}")
print()

buckets = {"conf<0.4 (->None)": [], "conf>=0.4 False": [], "conf>=0.4 True": []}
for ind_id in sorted(soft_ids):
    d = details[ind_id]
    conf  = d.get("confidence", 0.5)
    score = d.get("score", False)
    if conf < 0.4:
        buckets["conf<0.4 (->None)"].append((ind_id, conf, score))
    elif not score:
        buckets["conf>=0.4 False"].append((ind_id, conf, score))
    else:
        buckets["conf>=0.4 True"].append((ind_id, conf, score))

for label, items in buckets.items():
    print(f"=== {label}: {len(items)} ===")
    for ind_id, conf, score in items[:8]:
        print(f"  {ind_id:<20} conf={conf:.2f}  score={score}")
    if len(items) > 8:
        print(f"  ... и ещё {len(items)-8}")
    print()
