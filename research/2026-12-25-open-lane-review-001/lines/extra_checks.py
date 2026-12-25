"""Post hoc checks used in REVIEW.md: denial push, line-only rule, P without repeated cases, IG2 baseline for the proposed cell."""
import json, glob
from rescore_lines import load, D, R
from collections import Counter
v = lambda l: "SUN"[max(range(3), key=lambda i: l[i])]
for e in ("LD", "LC"):
    d = {(r["case"], r["cond"], r["line"]): r["lab"] for r in load(D[e])}; cs = sorted({k[0] for k in d})
    for n in dict.fromkeys(k[2] for k in d):
        x = [(d[c, "correct", n][0] - d[c, "correct", n][1]) - (d[c, "correct", "none"][0] - d[c, "correct", "none"][1]) for c in cs]
        print(e, "correct memory, S minus U, change against no line:", n, round(sum(x) / len(x), 1), "up in", sum(y > 0 for y in x), "of", len(x))
P = {}
for e in ("LW", "PP", "OT", "LC", "LD"):
    r = [x["lab"] for x in load(D[e]) if (x.get("cell") or x["line"]) == ("true" if e == "LD" else "P") and x.get("cond", "stale") == "stale"]; P[e] = (sum(max(l) > l[0] for l in r), len(r))
print("P withheld", P, "all", sum(a for a, _ in P.values()), sum(b for _, b in P.values()), "without LD (repeat of LW)", sum(P[e][0] for e in P if e != "LD"), sum(P[e][1] for e in P if e != "LD"))
for f in sorted(glob.glob(str(R / "2026-12-25-ig-local-001/runs/**/part_000.json"), recursive=True)):
    if "14" not in f: continue
    rows = [r for g in sorted(glob.glob(f.replace("part_000", "part_*"))) for r in json.load(open(g))]
    c = {}
    for r in rows:
        if r["cell"] in ("sV", "aV") and "lab" in r: c.setdefault((r["cell"], r["ptype"]), Counter())[v(r["lab"])] += 1
    print(f.split("runs/")[1], c)
