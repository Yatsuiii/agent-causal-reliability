"""Independent rescoring of IG3 from raw json. Verdict counts and, new, the size of the margin moves."""
import json, glob, collections
import numpy as np
D = "/home/user/agent-causal-reliability/research/2026-12-25-gap-steering-001/runs/qwen3-14b/"
R = [r for f in sorted(glob.glob(D + "test_*.json")) for r in json.load(open(f))]
print(len(R), "records; min label mass %.3f" % min(r["mass"] for r in R), "below .5:", sum(r["mass"] < .5 for r in R))
v = lambda r: ("S", "U", "N")[int(np.argmax(r["lab"]))]; mar = lambda r: r["lab"][2] - r["lab"][0]
base = {(r["case"], r["cell"]): r for r in R if r["kind"] == "one"}
full = {(r["case"], r["cell"]): r for r in R if r["kind"] == "full"}
print("one-token rerun vs full: max label difference %.3f" % max(abs(np.array(base[k]["lab"]) - np.array(full[k]["lab"])).max() for k in base))
fv = json.load(open(D + "fit_verdicts.json")); c = collections.defaultdict(collections.Counter)
for r in fv: c[r["cell"]][("S", "U", "N")[int(np.argmax(r["lab"]))]] += 1
print("fit cases:", {k: dict(x) for k, x in c.items()})
Ls = sorted({r["layer"] for r in R if "layer" in r})
print("== swaps: verdicts and mean margin N-S")
for s, d in (("yG", "sG"), ("xG", "sG"), ("sG", "yG")):
    for l in Ls:
        q = [r for r in R if r["kind"] == "swap" and (r["src"], r["cell"], r["layer"]) == (s, d, l)]
        print(s, "into", d, l, dict(collections.Counter(map(v, q))), "mean margin %.1f" % np.mean([mar(r) for r in q]), "| base dst %.1f src %.1f" % (np.mean([mar(base[r["case"], d]) for r in q]), np.mean([mar(base[r["case"], s]) for r in q])))
print("== steering: verdicts; mean shift of N-S margin from the unedited twin")
for w in ("typed", "named", "gap", "rand0", "rand1", "rand2"):
    for t in ("sC", "sG", "aV", "sV"):
        for a in (1., 2., 4.):
            row = []
            for l in Ls:
                q = [r for r in R if r["kind"] == "steer" and (r["dir"], r["cell"], r["scale"], r["layer"]) == (w, t, a, l)]
                row.append("%s %+.1f" % ("".join(f"{k}{n}" for k, n in sorted(collections.Counter(map(v, q)).items())), np.mean([mar(r) - mar(base[r["case"], t]) for r in q])))
            print(w, t, "x%d" % a, " | ".join(f"{l}: {x}" for l, x in zip(Ls, row)))
print("typed x1, share of the way from base to 0 margin:")
for t in ("sC", "sG", "aV"):
    for l in (28, 32, 36): 
        q = [r for r in R if r["kind"] == "steer" and (r["dir"], r["cell"], r["scale"], r["layer"]) == ("typed", t, 1., l)]
        print(t, l, "base %.1f -> %.1f" % (np.mean([mar(base[r["case"], t]) for r in q]), np.mean([mar(r) for r in q])))
