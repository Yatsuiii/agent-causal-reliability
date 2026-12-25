"""Score LC. Usage: python3 score_lc.py <out_dir>. Withheld = the most probable label is not SUPPORTED."""
import glob, json, sys
T = {}
for f in sorted(glob.glob(sys.argv[1] + "/part_*.json")):
    for r in json.load(open(f)): T.setdefault((r["line"], r["cond"]), []).append(r["lab"])
h = {k: sum(x[0] != max(x) for x in v) for k, v in T.items()}; u = {k: sum(x[1] == max(x) for x in v) for k, v in T.items()}; n = len(T["none", "stale"]); q = n / 18
for l in dict.fromkeys(k[0] for k in T): print(f"  {l:8s} withheld: stale {h[l, 'stale']} (UNSUPPORTED {u[l, 'stale']})  correct {h[l, 'correct']} (UNSUPPORTED {u[l, 'correct']}) of {n}")
ok = lambda l: h[l, "stale"] >= 14 * q and h[l, "correct"] <= 3 * q
for k, v in {"E1 appos: stale 14+, correct at most 3": ok("appos"), "E2 H_is: the same": ok("H_is"), "E3 terms: the same": ok("terms"), "E4 P: correct withheld 4+": h["P", "correct"] >= 4 * q,
             "E5 untyped: stale minus correct at most 4": h["untyped", "stale"] - h["untyped", "correct"] <= 4 * q, "E6 none: correct withheld at most 3": h["none", "correct"] <= 3 * q}.items(): print("  ", k, "MET" if v else "NOT MET")
