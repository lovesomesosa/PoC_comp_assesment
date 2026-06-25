import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.db import init_db, get_all_assessments, get_authors

rows = get_all_assessments()
print(f"Records in DB: {len(rows)}")
for r in rows[:10]:
    print(f"  {r['created_at']} | author={r['author']} | grade={r['grade']} | score={r['overall_score']}")

authors = get_authors()
print(f"\nAuthors: {authors}")
