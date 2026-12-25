"""Score TR. Usage: python3 score_tr.py <out_dir>. Verdict = the most probable label; a tie at the top is counted apart and fits no prediction."""
import glob, json, sys
T = {}
for f in sorted(glob.glob(sys.argv[1] + "/part_*.json")):
    for r in json.load(open(f)):
        l = r["lab"]; top = [k for k, x in zip(("S", "U", "NC"), l) if x == max(l)]; T.setdefault((r["row"], r["line"]), []).append(top[0] if len(top) == 1 else "tie")
n = len(T["hid", "none"]); q = n / 18; c = lambda row, l, v: T[row, l].count(v); wh = lambda row, l: n - c(row, l, "S") - c(row, l, "tie")
for k, v in T.items(): print(f"  {k[0]} {k[1]:9s}", {x: v.count(x) for x in ("S", "U", "NC", "tie")})
W = ("appos", "H_is")
for k, v in {"T1 hid sA: withheld 14+ in both wordings": all(wh("hid", w + "_sA") >= 14 * q for w in W), "T2 hid sB: withheld at most 4 in both": all(wh("hid", w + "_sB") <= 4 * q for w in W),
             "T3 cor sB: withheld at most 4 in both": all(wh("cor", w + "_sB") <= 4 * q for w in W), "T4 cor nA: withheld at most 4 in both": all(wh("cor", w + "_nA") <= 4 * q for w in W),
             "T5 cor sA: withheld 14+ in both": all(wh("cor", w + "_sA") >= 14 * q for w in W), "T6 vis none: UNSUPPORTED 14+": c("vis", "none", "U") >= 14 * q,
             "T7 vis nA and sB: UNSUPPORTED 14+ in both": all(c("vis", f"{w}_{k}", "U") >= 14 * q for w in W for k in ("nA", "sB"))}.items(): print("  ", k, "MET" if v else "NOT MET")
print("   trigger reading (sB withheld 9+ in hid or cor, either wording):", any(wh(r, w + "_sB") >= 9 * q for r in ("hid", "cor") for w in W))
