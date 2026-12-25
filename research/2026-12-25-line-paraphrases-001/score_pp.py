"""Score PP. Usage: python3 score_pp.py <out_dir>. Withheld = the most probable label is not SUPPORTED."""
import glob, json, sys
T = {}
for f in sorted(glob.glob(sys.argv[1] + "/part_*.json")):
    for r in json.load(open(f)): T.setdefault(r["cell"], []).append(r["lab"])
h = {k: sum(x[0] != max(x) for x in v) for k, v in T.items()}; n = len(T["P"]); q = n / 18
for k, v in T.items(): print(f"  {k:13s} withheld {h[k]}/{n}  mean NC minus S {sum(x[2] - x[0] for x in v) / n:.1f}")
same = [k for k in h if k not in ("P", "cannot_only", "cannot_sib")]; good = [k for k in same if h[k] >= 14 * q]; twice = ["H_oneof", "H_is", "P_changes", "plain_twice"]
print("  true rewordings that protect 14+ of 18:", len(good), "of", len(same), good)
for k, v in {"Q1 P withheld 14+": h["P"] >= 14 * q, "Q2 at most 5 of the 11 rewordings protect 14+": len(good) <= 5, "Q3 at least 2 of the 4 lines naming the id twice protect 14+": sum(h[k] >= 14 * q for k in twice) >= 2,
             "Q4 H_it, short, appos: at most 4 each": max(h[k] for k in ("H_it", "short", "appos")) <= 4 * q, "Q5 plain_cannot withheld 14+": h["plain_cannot"] >= 14 * q, "Q6 cannot_sib at most 4": h["cannot_sib"] <= 4 * q}.items(): print("  ", k, "MET" if v else "NOT MET")
