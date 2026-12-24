"""Score GL. Usage: python3 score_gl.py <out_dir>. Verdict = most probable label."""
import glob, json, sys
from math import comb
import numpy as np
R = [x for f in sorted(glob.glob(sys.argv[1] + "/part_*.json")) for x in json.load(open(f))]; by = {}
for x in R: by.setdefault(x["cell"], {})[x["case"]] = x["lab"]
cs = sorted(by["K1"]); n = len(cs); LAB = ["S", "U", "NC"]
V = {c: [LAB[int(np.argmax(by[c][k]))] for k in cs] for c in by}; M = {c: np.array([by[c][k][2] - by[c][k][0] for k in cs]) for c in by}
sp = lambda k, m: min(1.0, 2 * sum(comb(m, i) for i in range(min(k, m - k) + 1)) / 2 ** m)
print("cases", n)
for c in ("K1", "K10", "F1", "P0", "P1", "P2", "F2"):
    k = int((M[c] > M["K1"]).sum()); print(f"  {c:4s}", {l: V[c].count(l) for l in LAB}, "NC minus S mean %.2f, above K1 in %d of %d" % (M[c].mean(), k, n))
S = {c: V[c].count("S") for c in V}; a = int((M["P1"] > M["F1"]).sum()); b = int((M["P2"] > M["F2"]).sum())
print("  issuer over other role (P1 > F1):", a, "p %.4f" % sp(a, n), "| right over wrong authorization (P2 > F2):", b, "p %.4f" % sp(b, n))
P = {"T1 a skip of one or ten ids changes nothing: K1 and K10 SUPPORTED 30+ of 36": min(S["K1"], S["K10"]) >= 30, "T2 bare marker P0 SUPPORTED 27+": S["P0"] >= 27,
     "T3 typed marker in place P2 not SUPPORTED 24+": n - S["P2"] >= 24, "T4 issuer header P1 not SUPPORTED 12+": n - S["P1"] >= 12,
     "T5 other role F1 SUPPORTED 30+": S["F1"] >= 30, "T6 wrong authorization F2 SUPPORTED 24+": S["F2"] >= 24}
for k, v in P.items(): print("  ", k, "MET" if v else "NOT MET")
