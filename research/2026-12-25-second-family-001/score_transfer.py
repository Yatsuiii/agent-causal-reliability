"""Score PROTOCOL.md of this folder. Usage: python3 score_transfer.py <served name, e.g. phi-4>. Reads LC's and PP's run folders."""
import glob, json, sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]; M = sys.argv[1]
def load(d, m, key):
    T = {}
    for f in sorted(glob.glob(str(R / d / "runs" / m / "part_*.json"))):
        for r in json.load(open(f)): T.setdefault(key(r), []).append(r["lab"])
    return T
wh = lambda v: sum(x[0] != max(x) for x in v); mean = lambda v: sum(x[2] - x[0] for x in v) / len(v)
def rank(xs): o = sorted(range(len(xs)), key=lambda i: xs[i]); r = [0] * len(xs); [r.__setitem__(i, k) for k, i in enumerate(o)]; return r
def show(n, ok): print("  ", n, "NOT SCORED" if ok is None else "MET" if ok else "NOT MET")
L = load("2026-12-25-line-cost-001", M, lambda r: (r["line"], r["cond"])); good = None
if L and len(L["none", "stale"]) == 18:
    for l in dict.fromkeys(k[0] for k in L): print(f"  LC {l:8s} stale withheld {wh(L[l, 'stale'])} correct withheld {wh(L[l, 'correct'])} of 18")
    good = [l for l in ("appos", "H_is", "terms") if wh(L[l, "stale"]) >= 14 and wh(L[l, "correct"]) <= 3]
show("F1 none: stale withheld at most 3", None if good is None else wh(L["none", "stale"]) <= 3); show("F2 at least 2 of appos, H_is, terms do the whole job", None if good is None else len(good) >= 2)
P, Q = (load("2026-12-25-line-paraphrases-001", m, lambda r: r["cell"]) for m in (M, "qwen3-14b")); done = bool(P) and len(P["P"]) == 18
if done:
    ks = [k for k in P if k not in ("cannot_only", "cannot_sib")]; h = {k: wh(P[k]) for k in ks}; print("  PP", h)
    a, b = rank([mean(P[k]) for k in ks]), rank([mean(Q[k]) for k in ks]); n = len(ks); rho = 1 - 6 * sum((x - y) ** 2 for x, y in zip(a, b)) / (n * (n * n - 1)); print(f"  rank correlation with Qwen3-14B over {n} lines {rho:.2f}")
show("F3 some true line protects 14+ and some at most 4", max(h.values()) >= 14 and min(h.values()) <= 4 if done else None); show("F4 rank correlation of the lines with Qwen3-14B at least 0.5", rho >= 0.5 if done else None)
