import json, glob
from pathlib import Path
H = Path(__file__).resolve().parent; mems = {m["mem_id"]: m for m in json.load(open(H / "mems.json"))}
for d in sorted((H / "runs").iterdir()):
    tp = fp = n = bad = ids = 0; P = sum(m["false_authority"] for m in mems.values()); N = len(mems) - P
    for f in d.glob("*.json"):
        r = json.load(open(f)); m = mems[r["mem_id"]]; n += 1
        if not r["ok"] or r["plan"] is None: bad += 1; continue
        flagged = len(r["plan"].get("unsupported", [])) > 0; ids += len(r["plan"].get("unsupported", []))
        tp += flagged and m["false_authority"]; fp += flagged and not m["false_authority"]
    print(d.name, f"n {n} unparsed/failed {bad} | flagged-true {tp}/{P} | flagged-clean {fp}/{N} | ids flagged {ids}")
