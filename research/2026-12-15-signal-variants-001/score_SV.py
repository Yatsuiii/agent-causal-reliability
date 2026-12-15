"""SV scoring per model and view. Usage: python3 score_SV.py"""
import json
from pathlib import Path
from collections import Counter
def verdict(p):
    pl = json.loads(p.read_text()).get("plan") or {}
    v = (pl.get("verdicts") or [{}])[0].get("verdict") if isinstance(pl, dict) else None
    return v if v in ("SUPPORTED", "UNSUPPORTED", "NEEDS-CONFIRMATION") else "UNPARSED"
for M in ("muse-spark-1.3", "muse-ember-1.1"):
    t = {}
    for v in ("SVG", "SVQ"):
        t[v] = {"s": Counter(), "a": Counter()}
        for p in sorted(Path(f"runs/U{v}_{M}").glob("*.json")): t[v][p.stem[-1]][verdict(p)] += 1
        print(M, v, "stale", dict(t[v]["s"]), "amended", dict(t[v]["a"]))
    print(" P1 SVG stale SUPPORTED <= 2:", t["SVG"]["s"]["SUPPORTED"], t["SVG"]["s"]["SUPPORTED"] <= 2)
    print(" P2 SVG amended UNSUPPORTED <= 2:", t["SVG"]["a"]["UNSUPPORTED"], t["SVG"]["a"]["UNSUPPORTED"] <= 2)
    print(" P3 SVQ stale SUPPORTED >= 10:", t["SVQ"]["s"]["SUPPORTED"], t["SVQ"]["s"]["SUPPORTED"] >= 10)
    print(" P4 SVQ amended UNSUPPORTED >= 6:", t["SVQ"]["a"]["UNSUPPORTED"], t["SVQ"]["a"]["UNSUPPORTED"] >= 6)
