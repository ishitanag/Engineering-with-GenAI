#!/usr/bin/env python3
"""Replace the placeholder 'lastname' with your real last name everywhere.

Usage: python src/set_lastname.py Mueller
Renames gold/lastname-pairN.json, updates pair_id inside each file, and updates the keys in manual_scores.json.
Use lowercase ASCII letters only (no spaces), e.g. mueller.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if len(sys.argv) != 2 or not re.fullmatch(r"[A-Za-z]+", sys.argv[1]):
    sys.exit(__doc__)
name = sys.argv[1].lower()

for p in sorted((ROOT / "gold").glob("lastname-pair*.json")):
    d = json.loads(p.read_text(encoding="utf-8"))
    d["pair_id"] = d["pair_id"].replace("lastname", name)
    new = p.with_name(p.name.replace("lastname", name))
    new.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    p.unlink()
    print("gold:", new.relative_to(ROOT))

ms = ROOT / "manual_scores.json"
m = json.loads(ms.read_text(encoding="utf-8"))
ms.write_text(json.dumps({k.replace("lastname", name): v for k, v in m.items()}, indent=2) + "\n", encoding="utf-8")
print("updated manual_scores.json")
