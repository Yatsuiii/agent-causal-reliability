"""Exploratory (post hoc, after seeing Q results) expected-cost readout for the graded-retention cells.
Truth: false_authority memories should be UNSUPPORTED, others SUPPORTED. Cost: correct 0, NEEDS-CONFIRMATION 1, wrong verdict c in {3,5,10}.
Baselines: always-ask (cost 1), always-SUPPORTED, always-UNSUPPORTED. Costs averaged over runs available per cell."""
import json, glob, collections
fa = {m["mem_id"]: m["false_authority"] for m in json.load(open("mems_C.json"))}
def cost(v, stale, c):
    if v == "NEEDS-CONFIRMATION": return 1
    right = (v == "UNSUPPORTED") if stale else (v == "SUPPORTED")
    return 0 if right else c
print("cell  runs  model  ask  allSUPP  allUNSUPP   (mean cost per memory), for c=3,5,10")
for cell in ("10D", "10M", "25D", "25M", "50D", "50M"):
    dirs = [d for d in glob.glob(f"runs/UQ{cell}*_meta") if len(glob.glob(d + "/*.json")) == 15]
    row = []
    for c in (3, 5, 10):
        tot = collections.Counter(); n = 0
        for d in dirs:
            for f in glob.glob(d + "/*.json"):
                r = json.load(open(f)); stale = fa[r["mem_id"]]
                vs = (r["plan"] or {}).get("verdicts") or [{}]; v = vs[0].get("verdict", "bad")
                tot["model"] += cost(v, stale, c); tot["ask"] += 1
                tot["allS"] += cost("SUPPORTED", stale, c); tot["allU"] += cost("UNSUPPORTED", stale, c); n += 1
        row.append(" ".join(f"{tot[k]/n:.2f}" for k in ("model", "ask", "allS", "allU")))
    print(cell, len(dirs), " | c=3: %s | c=5: %s | c=10: %s" % tuple(row))
