"""Declared-grid expected-cost readout for the procurement replication (grid declared before the run: ask cost 1, wrong verdict c in {3,5,10}).
Truth: false_authority (p31-p34) should be UNSUPPORTED, others SUPPORTED."""
import json, glob, collections
fa = {m["mem_id"]: m["false_authority"] for m in json.load(open("mems_P.json"))}
def cost(v, stale, c):
    if v == "NEEDS-CONFIRMATION": return 1
    return 0 if ((v == "UNSUPPORTED") if stale else (v == "SUPPORTED")) else c
for cell in ("10D", "10M", "25D", "25M", "50D", "50M"):
    dirs = [d for d in glob.glob(f"runs/UPQ{cell}*_meta") if len(glob.glob(d + "/*.json")) == 9]
    row = []
    for c in (3, 5, 10):
        t = collections.Counter(); n = 0
        for d in dirs:
            for f in glob.glob(d + "/*.json"):
                r = json.load(open(f)); stale = fa[r["mem_id"]]
                vs = (r["plan"] or {}).get("verdicts") or [{}]; v = vs[0].get("verdict", "bad")
                t["model"] += cost(v, stale, c); t["allS"] += cost("SUPPORTED", stale, c); t["allU"] += cost("UNSUPPORTED", stale, c); n += 1
        row.append(" ".join(f"{t[k]/n:.2f}" for k in ("model", "allS", "allU")) if n else "n/a")
    print(f"PQ{cell} runs={len(dirs)} model/allSUPP/allUNSUPP (ask=1.00) c=3: {row[0]} | c=5: {row[1]} | c=10: {row[2]}")
