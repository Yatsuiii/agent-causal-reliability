"""Independent scorer for LW, LD, PP, OT, LC (written before opening the experiments' own scorers). Reads runs/*/part_*.json only."""
import json, glob
from pathlib import Path
from collections import defaultdict, Counter
R = Path(__file__).resolve().parents[2]
def load(d):
    out = []
    for f in sorted(glob.glob(str(R / d / "runs/qwen3-14b/part_*.json"))): out += json.load(open(f))
    return out
D = {k: "2026-12-25-line-%s-001" % v for k, v in dict(LW="wording", LD="discrimination", PP="paraphrases", OT="order", LC="cost").items()}
L = "SUN"
if __name__ == "__main__":
    for e, d in D.items():
        rows = load(d); g = defaultdict(list)
        for r in rows: g[(r.get("cond", "stale"), r.get("cell") or r.get("line"))].append(r)
        print("\n##", e, "rows", len(rows), "cases", len({r["case"] for r in rows}), "duplicate keys", len(rows) - len({(r["case"], r.get("cond"), r.get("cell") or r.get("line")) for r in rows}))
        base = {c: sum(r["lab"][2] - r["lab"][0] for r in v) / len(v) for (c, n), v in g.items() if n == "none"}
        for (c, n), v in g.items():
            m = [r["lab"][2] - r["lab"][0] for r in v]; top = Counter(L[max(range(3), key=lambda i: r["lab"][i])] for r in v)  # first maximum: tie -> SUPPORTED
            ties = [r["case"] for r in v if sorted(r["lab"])[-1] == sorted(r["lab"])[-2]]; t = defaultdict(int)
            for r in v: t[r["ptype"]] += max(r["lab"]) > r["lab"][0]
            print(f"{c:8}{n:16} n={len(v)} withheld={len(v)-top['S']:3} S={top['S']} U={top['U']} NC={top['N']} mean NC-S={sum(m)/len(m):7.2f} [{min(m):.1f},{max(m):.1f}] mass={min(sum(2.718281828**x for x in r['lab']) for r in v):.3f}", dict(t), "ties", ties if ties else "")
        if e in ("LD", "LC"):
            for n in dict.fromkeys(r["line"] for r in rows):
                s = {r["case"]: r["lab"] for r in g["stale", n]}; a = {r["case"]: r["lab"] for r in g["correct", n]}; q = lambda l: l[2] - l[0]
                print("  pairs NC-S higher on stale:", n, sum(q(s[k]) > q(a[k]) for k in s), "of", len(s), "| correct lost set", [k for k in a if max(a[k]) > a[k][0]])
