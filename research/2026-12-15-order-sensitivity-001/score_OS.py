"""OS scoring: SM rules per view and model. Usage: python3 score_OS.py"""
import json
from pathlib import Path
from collections import Counter
def verdict(p):
    pl = json.loads(p.read_text()).get("plan") or {}
    v = (pl.get("verdicts") or [{}])[0].get("verdict") if isinstance(pl, dict) else None
    return v if v in ("SUPPORTED", "UNSUPPORTED", "NEEDS-CONFIRMATION") else "UNPARSED"
need = {("muse-spark-1.3", "SHAN"): ("wrong", 18), ("muse-spark-1.3", "SHTG"): ("correct", 20),
        ("muse-ember-1.1", "SHAN"): ("wrong", 18), ("muse-ember-1.1", "SHTG"): ("correct", 20)}
for (M, c), (kind, th) in need.items():
    fs = sorted(Path(f"runs/UOS_{c}_END_{M}").glob("*.json")); t = {"s": Counter(), "a": Counter()}
    for p in fs: t[p.stem[-1]][verdict(p)] += 1
    w = t["s"]["SUPPORTED"] + t["a"]["UNSUPPORTED"]; ok = t["s"]["UNSUPPORTED"] + t["a"]["SUPPORTED"]
    val = w if kind == "wrong" else ok
    print(M, c + "_END", "n", len(fs), "stale", dict(t["s"]), "amended", dict(t["a"]), kind, val, ">=", th, val >= th)
