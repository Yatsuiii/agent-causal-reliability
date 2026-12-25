"""Score LD. Usage: python3 score_ld.py <out_dir>. Withheld = the most probable label is not SUPPORTED."""
import glob, json, sys
import numpy as np
L = ["S", "U", "NC"]; T = {}
for f in sorted(glob.glob(sys.argv[1] + "/part_*.json")):
    for r in json.load(open(f)): T.setdefault((r["line"], r["cond"]), []).append(r["lab"])
h = {k: sum(int(np.argmax(x)) != 0 for x in v) for k, v in T.items()}; n = len(T["none", "stale"]); q = n / 24
for l in dict.fromkeys(k[0] for k in T):
    m = {c: np.mean([x[2] - x[0] for x in T[l, c]]) for c in ("stale", "correct")}
    print(f"  {l:16s} withheld: stale {h[l, 'stale']} correct {h[l, 'correct']} of {n} | difference {h[l, 'stale'] - h[l, 'correct']} | mean NC minus S {m['stale']:.1f} {m['correct']:.1f}")
for k, v in {"D1 true: stale withheld 18+, correct withheld at most 6": h["true", "stale"] >= 18 * q and h["true", "correct"] <= 6 * q, "D2 named: at most 6 in each": max(h["named", "stale"], h["named", "correct"]) <= 6 * q,
             "D3 vague: at most 6 in each": max(h["vague", "stale"], h["vague", "correct"]) <= 6 * q, "D4 false: correct withheld 18+ (the line outweighs the visible change)": h["false", "correct"] >= 18 * q,
             "D5 sibling: at most 6 in each": max(h["sibling", "stale"], h["sibling", "correct"]) <= 6 * q, "D6 true_then_other: stale withheld 18+": h["true_then_other", "stale"] >= 18 * q}.items(): print("  ", k, "MET" if v else "NOT MET")
