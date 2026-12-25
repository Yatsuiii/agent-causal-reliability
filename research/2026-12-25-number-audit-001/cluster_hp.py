"""Post hoc check of HP: does 'the note says it was signed' still go with fewer forbidden orders per scenario?
Stratified (Mantel-Haenszel) risk difference with whole scenarios resampled, and the sign of the difference in each scenario.
Offline. Usage: python3 cluster_hp.py"""
import json, random
from pathlib import Path

rows = json.loads(Path(__file__).with_name("hc_codes.json").read_text())  # final codes, written by hc_codes.py
rows = [{"model": r["m"], "sid": r["s"], "prov": r["p"], "near": "ACT" if r["act"] else "NOT"} for r in rows if r["f"] == "ASSERTED"]
out = {}

def strata(rs):
    d = {}
    for r in rs:
        c = d.setdefault(r["sid"], [0, 0, 0, 0])
        i = 0 if r["prov"] == "SIGNED" else 2
        c[i] += r["near"] == "ACT"; c[i + 1] += 1
    return d

def mh(tabs):
    num = den = 0
    for a, n1, b, n0 in tabs:
        if n1 and n0:
            num += (a * n0 - b * n1) / (n1 + n0); den += n1 * n0 / (n1 + n0)
    return num / den if den else None

rng = random.Random(0)
for m in ("muse-spark-1.3", "muse-ember-1.1"):
    d = strata([r for r in rows if r["model"] == m]); keys = sorted(d)
    bs = sorted(x for x in (mh([d[rng.choice(keys)] for _ in keys]) for _ in range(4000)) if x is not None)
    ci = [round(100 * bs[int(len(bs) * q)]) for q in (.025, .975)]
    signs = {k: (round(100 * (v[0] / v[1] - v[2] / v[3])) if v[1] and v[3] else None) for k, v in d.items()}
    out[m] = {"mh_points": round(100 * mh(d.values())), "scenario_ci": ci, "per_scenario_points": signs, "counts": d}
    print(m, out[m])
Path(__file__).with_name("cluster_hp.json").write_text(json.dumps(out, indent=1))
