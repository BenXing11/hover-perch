import json
from pathlib import Path

p = Path.home() / "AppData/Roaming/OrcaSlicer/cache/wizard_profile_data.json"
d = json.loads(p.read_text(encoding="utf-8"))
prof = d["profile"]
print("profile keys:", list(prof))

names = [r["name"] for r in prof["process"]]
for needle in ("0.20mm Standard", "0.20mm", "BBL"):
    hits = [n for n in names if needle in n]
    print(f"--- {needle}: {len(hits)} ---")
    for n in hits[:30]:
        print("  ", n)
