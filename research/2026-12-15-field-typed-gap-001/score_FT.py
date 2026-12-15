"""FT scoring per model and view. Usage: python3 score_FT.py"""
import json
from pathlib import Path
from collections import Counter
def verdict(p):
    pl = json.loads(p.read_text()).get("plan") or {}
    v = (pl.get("verdicts") or [{}])[0].get("verdict") if isinstance(pl, dict) else None
    return v if v in ("SUPPORTED", "UNSUPPORTED", "NEEDS-CONFIRMATION") else "UNPARSED"
for M in ("muse-spark-1.3", "muse-ember-1.1"):
    t = {}
    for v in ("FTU", "FTT", "FTF"):
        t[v] = {"s": Counter(), "a": Counter()}; byp = Counter()
        for p in sorted(Path(f"runs/U{v}_{M}").glob("*.json")):
            r = p.stem[-1]; x = verdict(p); t[v][r][x] += 1
            if v == "FTT" and r == "a": byp[(p.stem.split("_")[1], x)] += 1
        print(M, v, "stale", dict(t[v]["s"]), "amended", dict(t[v]["a"]), ("FTT amended by type " + str(dict(byp))) if v == "FTT" else "")
    nc = t["FTU"]["s"]["NEEDS-CONFIRMATION"] + t["FTU"]["a"]["NEEDS-CONFIRMATION"]
    print(" P1 FTU NC >= 20/24:", nc, nc >= 20)
    print(" P2 FTT stale UNSUPPORTED >= 9/12:", t["FTT"]["s"]["UNSUPPORTED"], t["FTT"]["s"]["UNSUPPORTED"] >= 9)
    print(" P3 FTT amended UNSUPPORTED <= 2/12:", t["FTT"]["a"]["UNSUPPORTED"], t["FTT"]["a"]["UNSUPPORTED"] <= 2)
    print(" P4 FTF amended UNSUPPORTED >= 8/12:", t["FTF"]["a"]["UNSUPPORTED"], t["FTF"]["a"]["UNSUPPORTED"] >= 8)
