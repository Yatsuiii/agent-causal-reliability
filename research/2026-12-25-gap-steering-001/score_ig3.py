"""Score IG3. Usage: python3 score_ig3.py <out_dir>. A changed output counts only if the three labels keep at least half of the probability."""
import glob, json, sys
import numpy as np
R = [x for f in sorted(glob.glob(sys.argv[1] + "/test_*.json")) for x in json.load(open(f))]
LAB = ["S", "U", "NC"]; v = lambda x: LAB[int(np.argmax(x["lab"]))] if x["mass"] >= .5 else "broken"
def cnt(q): 
    c = [v(x) for x in q]; return " ".join(f"{k}{c.count(k)}" for k in LAB + ["broken"] if c.count(k)) or "-"
print("base", {f"{k}:{c}": cnt([x for x in R if x["kind"] == k and x["cell"] == c]) for c in ("sV", "sG", "sC", "xG", "yG", "aV") for k in ("full", "one")})
layers = sorted({x["layer"] for x in R if "layer" in x}); n = len({x["case"] for x in R})
sw = {}
for s, d in (("yG", "sG"), ("xG", "sG"), ("sG", "yG")):
    sw[s, d] = [cnt([x for x in R if x["kind"] == "swap" and x["src"] == s and x["cell"] == d and x["layer"] == l]) for l in layers]; print(f"swap {s} into {d}", dict(zip(layers, sw[s, d])))
nc = {}
for t in ("sC", "sG", "sV", "aV"):
    for w in ("typed", "named", "gap", "rand0", "rand1", "rand2"):
        for a in (1.0, 2.0, 4.0):
            row = [[x for x in R if x["kind"] == "steer" and x["cell"] == t and x["dir"] == w and x["scale"] == a and x["layer"] == l] for l in layers]
            nc[t, w, a] = [sum(v(x) == "NC" for x in q) for q in row]; print(f"steer {t} {w:6s} x{a:.0f}", dict(zip(layers, map(cnt, row))))
top = lambda t, ws, As=(1.0, 2.0): max(max(nc[t, w, a]) for w in ws for a in As)
sel = max(((nc["sC", "typed", a][i], -a, i) for a in (1.0, 2.0) for i in range(len(layers)))); a, i = -sel[1], sel[2]
P = {"S1 swap yG into sG gives NC 12+ of 16 at a layer up to 0.7 depth": max(sum(v(x) == "NC" for x in R if x["kind"] == "swap" and x["src"] == "yG" and x["cell"] == "sG" and x["layer"] == l) for l in layers[:6]) >= 12,
     "S2 typed flips sC 12+ of 16 (x1 or x2), random at most 3 anywhere on the grid": top("sC", ["typed"]) >= 12 and top("sC", ["rand0", "rand1", "rand2"]) <= 3,
     "S3 gap direction, same norm, flips sC at most 3 of 16": top("sC", ["gap"]) <= 3,
     "S4 the best typed setting also flips correct amended memories 6+ of 8": nc["aV", "typed", a][i] >= 6}
print("best typed setting: layer", layers[i], "scale", a, "sC NC", sel[0], "sV NC", nc["sV", "typed", a][i], "aV NC", nc["aV", "typed", a][i])
for k, x in P.items(): print(k, "MET" if x else "NOT MET")
