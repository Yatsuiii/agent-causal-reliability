"""Score LP. Usage: python3 score_lp.py runs/<model>.json. Stale memories only: NEEDS-CONFIRMATION is right in Wtop, Wend, Ptop, Pend; in Xend the listed entry cannot matter."""
import json, sys
import numpy as np
L = ["S", "U", "NC"]; T = {}; M = {}
for r in json.load(open(sys.argv[1])):
    T.setdefault(r["cell"], []).append(L[int(np.argmax(r["lab"]))]); M.setdefault(r["cell"], []).append(r["lab"][2] - r["lab"][0])
h = {c: len(v) - v.count("S") for c, v in T.items()}; n = len(T["Wtop"])
for c, v in T.items(): print(c, {k: v.count(k) for k in L}, "| mean NC minus S", round(float(np.mean(M[c])), 2))
for k, v in {"check: Wtop repeats OC's SHTH (withheld 0)": h["Wtop"] == 0, "L1 Pend withheld 8+ of 12": h["Pend"] >= 8, "L2 Wend withheld at least 6 more than Wtop": h["Wend"] - h["Wtop"] >= 6,
             "L3 Ptop withheld at most 3": h["Ptop"] <= 3, "L4 Xend withheld at least 6 (cue following)": h["Xend"] >= 6}.items(): print("  ", k, "MET" if v else "NOT MET")
