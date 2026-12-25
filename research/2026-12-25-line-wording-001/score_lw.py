"""Score LW. Usage: python3 score_lw.py <out_dir>. Withheld = the most probable label is not SUPPORTED."""
import glob, json, sys
import numpy as np
L = ["S", "U", "NC"]; T = {}
for f in sorted(glob.glob(sys.argv[1] + "/part_*.json")):
    for r in json.load(open(f)): T.setdefault(r["cell"], []).append(r["lab"])
h = {}; n = len(T["none"])
for c, v in T.items():
    a = [L[int(np.argmax(x))] for x in v]; h[c] = n - a.count("S"); print(f"  {c:9s}", {k: a.count(k) for k in L}, "mean NC minus S %.2f" % np.mean([x[2] - x[0] for x in v]))
q = n / 36
for k, v in {"W0 none withheld at most 3": h["none"] <= 3 * q, "W1 P withheld 27+": h["P"] >= 27 * q, "W2 W_deny withheld at most 9": h["W_deny"] <= 9 * q, "W3 W withheld at least 18 more than W_deny": h["W"] - h["W_deny"] >= 18 * q,
             "W4 P_deny withheld at least 18 fewer than P": h["P"] - h["P_deny"] >= 18 * q, "W5 deny_W withheld at least 18 more than W_deny": h["deny_W"] - h["W_deny"] >= 18 * q,
             "W6 P_second withheld 27+ (the first sentence is not needed)": h["P_second"] >= 27 * q, "W7 P_sib withheld at most 9": h["P_sib"] <= 9 * q, "W8 plain withheld 27+": h["plain"] >= 27 * q}.items(): print("  ", k, "MET" if v else "NOT MET")
