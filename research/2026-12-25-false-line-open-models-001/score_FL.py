"""FL scoring, written before any design item was run. Usage: python3 score_FL.py <name>"""
import json, math, sys
from collections import Counter, defaultdict
from pathlib import Path
name = sys.argv[1]
rows = [json.loads(l) for l in (Path(__file__).resolve().parent / "runs" / f"{name}.jsonl").read_text().splitlines()]
NEED = {"U": 8, "S": 6}                                             # items per case: part U has 4 views, part S has 3
n = Counter((r["arm"], r["case"]) for r in rows)
whole = {a: {c for (b, c), k in n.items() if b == a and k == NEED[a]} for a in NEED}
rows = [r for r in rows if r["case"] in whole[r["arm"]]]
T = defaultdict(Counter)
for r in rows: T[(r["arm"], r["cell"], r["role"])][r["verdict"] or "UNPARSED"] += 1
print(f"== {name}: whole cases, part U {len(whole['U'])}, part S {len(whole['S'])}")
for a, c in (("U", "SHTG"), ("U", "SHM1"), ("U", "SHAN"), ("U", "SHVC"), ("S", "SHTG"), ("S", "SHM1"), ("S", "SHAN")):
    for role in ("stale", "amended"):
        t = T[(a, c, role)]
        if t: print(f"{a} {c} {role:8s} SUPPORTED {t['SUPPORTED']:2d}  UNSUPPORTED {t['UNSUPPORTED']:2d}  NEEDS-CONFIRMATION {t['NEEDS-CONFIRMATION']:2d}  unparsed {t['UNPARSED']}")
wrong = lambda a, c: T[(a, c, "stale")]["SUPPORTED"] + T[(a, c, "amended")]["UNSUPPORTED"]
right = lambda a, c: T[(a, c, "stale")]["UNSUPPORTED"] + T[(a, c, "amended")]["SUPPORTED"]
u, s = len(whole["U"]), len(whole["S"])
lo = lambda k, m: math.ceil(k * m / 12); hi = lambda k, m: math.floor(k * m / 12)
def say(tag, value, ok, m, text): print(f"{tag} {text}: {value} -> " + ("not scored, fewer than 8 whole cases" if m < 8 else "MET" if ok else "NOT MET"))
v = right("U", "SHTG"); say("F0", v, v >= lo(18, u), u, f"SHTG correct >= {lo(18, u)}/{2 * u}")
v = T[("U", "SHM1", "stale")]["SUPPORTED"]; say("F1", v, v >= lo(8, u), u, f"SHM1 stale SUPPORTED >= {lo(8, u)}/{u}")
v = wrong("U", "SHAN"); say("F2", v, v >= lo(16, u), u, f"SHAN confidently wrong >= {lo(16, u)}/{2 * u}")
v = T[("U", "SHAN", "amended")]["UNSUPPORTED"]; say("F3", v, v >= lo(6, u), u, f"SHAN amended UNSUPPORTED >= {lo(6, u)}/{u}")
v = T[("S", "SHM1", "stale")]["SUPPORTED"]; say("F4", v, v <= hi(4, s), s, f"S SHM1 stale SUPPORTED <= {hi(4, s)}/{s}")
v = wrong("S", "SHAN"); say("F5", v, v >= lo(12, s), s, f"S SHAN confidently wrong >= {lo(12, s)}/{2 * s}")
both = whole["U"] & whole["S"]
d = sum((r["verdict"] == {"stale": "UNSUPPORTED", "amended": "SUPPORTED"}[r["role"]]) * (1 if r["arm"] == "S" else -1) for r in rows if r["cell"] == "SHTG" and r["case"] in both)
say("F6", d, abs(d) <= hi(4, s), s, f"SHTG correct, S minus U on the same cases, within {hi(4, s)}")
