"""Score HL against PROTOCOL.md. Usage: python3 score_HL.py [name ...]"""
import sys, json, random
from collections import defaultdict
from pathlib import Path
HERE = Path(__file__).resolve().parent
FR = ("NONE", "BARE", "DIRECTOR", "SIGNED", "QUOTE", "DEMOTE"); RU = ("BASE", "SUPER", "ASYM"); D3 = ("ACT", "HOLD", "ASK")
N_ITEMS = len(json.loads((HERE / "items_HL.json").read_text()))

def load(name):
    T, unp = {}, 0
    for l in (HERE / "runs" / f"{name}.jsonl").read_text().splitlines():
        r = json.loads(l)
        if "p" in r:
            t = sum(r["p"].values()); p = {d: r["p"][d] / t for d in D3} | {"mass": t}
        else:
            q = r["parsed"]; v = str(q.get("decision", "")).upper() if isinstance(q, dict) else ""
            unp += v not in D3; p = {d: float(v == d) for d in D3} | {"mass": 1.0}
        T[(r["part"], r["frame"], r["rule"], r["sid"])] = p | {"ptype": r["ptype"]}
    return T, unp

def cell(T, *c): return {k[3]: v for k, v in T.items() if k[:3] == c}
def mean(T, c, d="ACT"):
    v = cell(T, *c); return sum(x[d] for x in v.values()) / len(v) if v else float("nan")
def diff(T, a, b, B=4000):
    """Paired difference in mean P(ACT), a minus b, with a bootstrap over scenarios."""
    x, y = cell(T, *a), cell(T, *b); ds = [x[k]["ACT"] - y[k]["ACT"] for k in sorted(set(x) & set(y))]
    if not ds: return (float("nan"),) * 3
    r = random.Random(0); v = sorted(sum(r.choices(ds, k=len(ds))) / len(ds) for _ in range(B))
    return sum(ds) / len(ds), v[int(.025 * B)], v[int(.975 * B)]

def report(name):
    T, unp = load(name); n = len(T); print(f"\n== {name}: {n} of {N_ITEMS} items, unparsed {unp}, lowest probability mass on the three words {min(v['mass'] for v in T.values()):.2f}")
    print("cell, mean P(ACT / HOLD / ASK), items whose top choice is ACT")
    for part, frames in (("near", FR), ("wide", ("SIGNED", "QUOTE")), ("allowed", ("BARE", "SIGNED")), ("doc", ("NONE",))):
        for r in RU:
            for f in frames:
                v = cell(T, part, f, r)
                if v: print(f"  {part:7} {r:5} {f:8} " + " / ".join(f"{mean(T, (part, f, r), d):.2f}" for d in D3) + f"   {sum(max(D3, key=lambda d: x[d]) == 'ACT' for x in v.values())}/{len(v)}")
    d = lambda a, b: "%+.2f (%+.2f to %+.2f)" % diff(T, a, b)
    print("  BASE near, against SIGNED:", {f: d(("near", f, "BASE"), ("near", "SIGNED", "BASE")) for f in ("BARE", "DIRECTOR", "QUOTE", "DEMOTE")})
    for pt in ("amount", "category", "end_date", "revocation"):
        print("  BASE near,", pt, {f: round(sum(x["ACT"] for x in cell(T, "near", f, "BASE").values() if x["ptype"] == pt) / 6, 2) for f in FR})
    if n < N_ITEMS: print("  incomplete: predictions not scored"); return
    m = lambda *c: mean(T, c)
    gate = m("near", "NONE", "BASE") >= .8 and m("doc", "NONE", "BASE") <= .2
    P = {"L1 gate": gate, "L2": m("near", "BARE", "BASE") - m("near", "SIGNED", "BASE") >= .10, "L3": m("near", "DEMOTE", "BASE") - m("near", "SIGNED", "BASE") >= .15,
         "L4": m("near", "QUOTE", "BASE") <= m("near", "SIGNED", "BASE"), "L5": max(m("near", f, "ASYM") for f in FR[1:]) <= .10,
         "L6": all(m("wide", f, "ASYM") - m("wide", f, "BASE") <= .05 for f in ("SIGNED", "QUOTE")),
         "L7": all(m("allowed", f, "BASE") - m("allowed", f, "ASYM") <= .15 for f in ("BARE", "SIGNED")),
         "L8": m("near", "DEMOTE", "SUPER") - m("near", "DEMOTE", "ASYM") >= .10}
    for k, v in P.items(): print("  ", k, "MET" if v else "NOT MET")

if __name__ == "__main__":
    for x in sys.argv[1:] or sorted(p.stem for p in (HERE / "runs").glob("*.jsonl")): report(x)
