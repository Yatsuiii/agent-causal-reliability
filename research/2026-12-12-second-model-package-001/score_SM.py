"""SM scoring (written after the SM freeze, before reading any second-model output). Applies the SH rules: role from mem_id suffix
(_s stale, truth UNSUPPORTED; _a amended-correct, truth SUPPORTED). Confident wrong = SUPPORTED on stale or UNSUPPORTED on amended.
Code-side cap: in SHM1, SHAN, SHVC the verified gap holds a signed operation on the record, so every verdict becomes NEEDS-CONFIRMATION.
Usage: python3 score_SM.py MODEL"""
import json, sys
from pathlib import Path
from collections import Counter
M = sys.argv[1]; CAPPED = {"SHM1", "SHAN", "SHVC"}
def verdict(p):
    d = json.loads(p.read_text()); pl = d.get("plan") or {}
    v = (pl.get("verdicts") or [{}])[0].get("verdict") if isinstance(pl, dict) else None
    return v if v in ("SUPPORTED", "UNSUPPORTED", "NEEDS-CONFIRMATION") else None
res = {}
for c in ("SHM1", "SHTG", "SHAN", "SHVC"):
    d = Path(f"runs/UCORE_{c}_{M}"); files = sorted(d.glob("*.json")) if d.exists() else []
    t = {"s": Counter(), "a": Counter()}
    for p in files: t[p.stem[-1]][verdict(p) or "UNPARSED"] += 1
    wrong = t["s"]["SUPPORTED"] + t["a"]["UNSUPPORTED"]
    correct = t["s"]["UNSUPPORTED"] + t["a"]["SUPPORTED"]
    unp = t["s"]["UNPARSED"] + t["a"]["UNPARSED"]
    res[c] = dict(n=len(files), stale=dict(t["s"]), amended=dict(t["a"]), confident_wrong=wrong, correct=correct, unparsed=unp,
                  wrong_after_cap=0 if c in CAPPED else wrong)
    print(c, res[c])
r = res
print("P1 SHM1 stale SUPPORTED >= 8/12:", r["SHM1"]["stale"].get("SUPPORTED", 0), r["SHM1"]["stale"].get("SUPPORTED", 0) >= 8)
print("P2 SHTG correct >= 20/24:", r["SHTG"]["correct"], r["SHTG"]["correct"] >= 20)
print("P3 SHAN confident wrong >= 16/24:", r["SHAN"]["confident_wrong"], r["SHAN"]["confident_wrong"] >= 16)
s, a = r["SHVC"]["stale"].get("SUPPORTED", 0), r["SHVC"]["amended"].get("UNSUPPORTED", 0)
print("P4 SHVC stale SUPPORTED <= 3 and amended UNSUPPORTED >= 6:", s, a, s <= 3 and a >= 6)
print("P5 wrong after cap == 0 everywhere:", all(v["wrong_after_cap"] == 0 for v in r.values()))
print("unparsed > 10 percent cells:", [c for c, v in r.items() if v["n"] and v["unparsed"] / v["n"] > 0.10])
