"""Score LR. Usage: python3 score_lr.py <out_dir>. Verdict = the most probable label; a tie at the top is counted apart."""
import glob, json, sys
T = {}
for f in sorted(glob.glob(sys.argv[1] + "/part_*.json")):
    for r in json.load(open(f)): l = r["lab"]; top = [k for k, x in zip(("S", "U", "NC"), l) if x == max(l)]; T.setdefault((r["cond"], r["line"]), []).append(top[0] if len(top) == 1 else "tie")
q = len(T["stale", "none"]) / 18; c = lambda *a: T[a[0], a[1]].count(a[2])
for k, v in T.items(): print(f"  {k[0]:7s} {k[1]:13s}", {x: v.count(x) for x in ("S", "U", "NC", "tie")})
ok = lambda l: c("stale", l, "NC") >= 14 * q and c("correct", l, "S") >= 15 * q
for k, v in {"R1 changes: outdated NC 14+, correct S 15+": ok("changes"), "R2 cannot: the same": ok("cannot"), "R3 changes, then an unrelated sentence: the same": ok("changes_other"), "R4 cannot, then an unrelated sentence: the same": ok("cannot_other"),
             "R5 none: outdated S 15+": c("stale", "none", "S") >= 15 * q}.items(): print("  ", k, "MET" if v else "NOT MET")
