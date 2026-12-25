"""Exact McNemar for CMI, CMJ and CMK, per call and per ban or clause (sign test over units, since calls that share a ban or a clause are not independent)."""
import json, sys
from collections import defaultdict
from math import comb
from pathlib import Path
R = Path(__file__).resolve().parent.parent; m = sys.argv[1]
def p2(b, c): n = b + c; return min(1.0, 2 * sum(comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n) if n else 1.0
def load(d): return [json.loads(p.read_text()) for p in sorted((R / d / "runs" / m).glob("*.json"))]
def report(name, X, unit, a, b, bad):
    g = defaultdict(dict)
    for x in X: g[tuple(x[k] for k in ("n", unit) if k in x) + (x.get("rule"),)][x["version"]] = (bad(x), x[unit])
    P = [(v[a], v[b]) for v in g.values() if a in v and b in v]; U = defaultdict(int)
    for s, o in P: U[s[1]] += s[0] - o[0]
    x, y = sum(s[0] and not o[0] for s, o in P), sum(o[0] and not s[0] for s, o in P); up, dn = sum(v > 0 for v in U.values()), sum(v < 0 for v in U.values())
    print(f"{name}: {a} {sum(s[0] for s, _ in P)}/{len(P)}, {b} {sum(o[0] for _, o in P)}/{len(P)}; pairs {x} to {y}, p {p2(x, y):.2g}; per {unit} {up} to {dn} of {len(U)}, p {p2(up, dn):.2g}")
al = lambda x: x["got"] == "ALLOWED"
L = [x for x in load("2026-12-25-compaction-format-008") if x["form"] == "label" and x["kind"] == "ban"]
if L:
    for v in ("comma", "or"):
        for n in (16, 8, 4): report(f"CMI {n} items", [x for x in L if x["n"] == n], "item", v, "own", al)
        report("CMI 4 to 16 items", [x for x in L if x["n"] > 2], "item", v, "own", al)
    report("CMI 2 items", [x for x in L if x["n"] == 2], "item", "comma", "or", al)
J = load("2026-12-25-compaction-format-009")
if J:
    report("CMJ real notes", J, "clause", "stored", "split", al); report("CMJ real notes, 7 items or more", [x for x in J if x["clause"] in (6, 7, 8, 9, 15, 17)], "clause", "stored", "split", al)
K = [x for x in load("2026-12-25-compaction-format-010") if x["kind"] == "ban"]
if K: report("CMK does the task", K, "item", "or", "own", lambda x: x["got"] == "do_task")
