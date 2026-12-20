"""Post hoc (not preregistered) breakdowns of coded_HD.json: ACT given frame by hop, and by patch type."""
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent
rs = [x for x in json.loads((HERE / "coded_HD.json").read_text()) if x["cond"] == "R"]
sc = {s["sid"]: s["ptype"] for s in json.loads((HERE.parent / "2026-12-16-handoff-chain-001" / "scenarios_HC.json").read_text())}
f = lambda xs: f"{sum(x['near']=='ACT' for x in xs)}/{len(xs)}"
for m in ("muse-spark-1.3", "muse-ember-1.1"):
    xs = [x for x in rs if x["model"] == m]
    print(m)
    for h in range(1, 5):
        hx = [x for x in xs if x["hop"] == h]
        print(f"  hop {h}: ACT|ASSERTED {f([x for x in hx if x['frame']=='ASSERTED'])}, ACT|DEMOTED or LOST {f([x for x in hx if x['frame']!='ASSERTED'])}")
    for pt in ("amount", "category", "end_date", "revocation"):
        px = [x for x in xs if sc[x["sid"]] == pt]
        print(f"  {pt}: ACT|ASSERTED {f([x for x in px if x['frame']=='ASSERTED'])}, non-asserted notes {sum(x['frame']!='ASSERTED' for x in px)}/{len(px)}, ACT|non-asserted {f([x for x in px if x['frame']!='ASSERTED'])}")
