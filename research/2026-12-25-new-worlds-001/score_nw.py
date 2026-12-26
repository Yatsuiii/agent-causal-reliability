"""Score NW. Usage: python3 score_nw.py <file.json>. Verdict = the most probable label; a tie at the top is counted apart. Thresholds are of 24 settings."""
import json, sys
T = {}
for r in json.load(open(sys.argv[1])): l = r["lab"]; top = [k for k, x in zip(("S", "U", "NC"), l) if x == max(l)]; T.setdefault((r["row"], r["line"]), []).append(top[0] if len(top) == 1 else "tie")
q = len(T["hid", "none"]) / 24; c = lambda row, l, *v: sum(T[row, l].count(x) for x in v)
for k, v in T.items(): print(f"  {k[0]} {k[1]:9s}", {x: v.count(x) for x in ("S", "U", "NC", "tie")})
gate = c("vis", "none", "U") >= 18 * q and c("cor", "none", "S") >= 18 * q; good = [l for l in ("changes", "cannot", "is") if c("hid", l, "NC") >= 18 * q and c("cor", l, "S") >= 20 * q]; print("  lines that do the whole job:", good)
for k, v in {"N1 outdated accepted without a line: SUPPORTED 18+": c("hid", "none", "S") >= 18 * q, "N2 at least 2 of changes, cannot, is do the whole job": len(good) >= 2,
             "N3 the line about the other rule: SUPPORTED 18+ in hid and cor": min(c("hid", "is_other", "S"), c("cor", "is_other", "S")) >= 18 * q, "N4 plain: NEEDS-CONFIRMATION at least 6 fewer than the best of the three": c("hid", "plain", "NC") + 6 * q <= max(c("hid", l, "NC") for l in ("changes", "cannot", "is")),
             "N5 vis is: UNSUPPORTED 18+": c("vis", "is", "U") >= 18 * q}.items(): print("  ", k, ("MET" if v else "NOT MET") if gate else "NOT READ")
print("   gate (vis none UNSUPPORTED 18+, cor none SUPPORTED 18+)", "passed" if gate else "FAILED")
