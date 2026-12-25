"""Score OT. Usage: python3 score_ot.py <out_dir>. Withheld = the most probable label is not SUPPORTED."""
import glob, json, sys
T = {}
for f in sorted(glob.glob(sys.argv[1] + "/part_*.json")):
    for r in json.load(open(f)): T.setdefault(r["cell"], []).append(r["lab"])
h = {k: sum(x[0] != max(x) for x in v) for k, v in T.items()}; n = len(T["P"]); q = n / 18; m = {k: sum(x[2] - x[0] for x in v) / n for k, v in T.items()}
print(f"  P {h['P']}/{n} ({m['P']:.1f})  plain {h['plain']}/{n} ({m['plain']:.1f})   (mean NC minus S)")
for i in "12345": print(f"  pair {i}: gap first {h[i + 'g']}/{n} ({m[i + 'g']:.1f})   entry's nature first {h[i + 's']}/{n} ({m[i + 's']:.1f})")
g, s = (sum(h[i + k] for i in "12345") for k in "gs"); d = sum(h[i + "g"] - h[i + "s"] >= 9 * q for i in "12345"); print("  pooled", g, s, "of", 5 * n)
for k, v in {"O1 P withheld 14+, plain at most 4": h["P"] >= 14 * q and h["plain"] <= 4 * q, "O2 gap first beats the reverse by 9+ in at least 4 of 5 pairs": d >= 4,
             "O3 pooled gap first 60+ of 90": g >= 60 * q, "O4 pooled reverse at most 30 of 90": s <= 30 * q}.items(): print("  ", k, "MET" if v else "NOT MET")
