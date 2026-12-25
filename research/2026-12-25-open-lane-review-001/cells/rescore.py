"""Independent recount of OC, LP, GL, HO from runs/ only (stdlib, no existing scorer imported). Usage: python3 rescore.py"""
import json, math
from collections import defaultdict
from pathlib import Path
R = Path(__file__).resolve().parents[2]; V = ("S", "U", "NC")
rd = lambda p: json.loads(p.read_text())
win = lambda v, names: names[max(range(3), key=lambda i: v[i])]
mean = lambda x: sum(x) / len(x)
def binom2(k, n): return min(1, 2 * sum(math.comb(n, i) for i in range(min(k, n - k) + 1)) / 2 ** n)
def cp(k, n, a=.05):
    tail = lambda p, lo, hi: sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(lo, hi + 1))
    def solve(f):
        l, h = 0., 1.
        for _ in range(60):
            m = (l + h) / 2; l, h = (m, h) if f(m) else (l, m)
        return l
    return (0 if k == 0 else solve(lambda p: tail(p, k, n) < a / 2), 1 if k == n else solve(lambda p: tail(p, 0, k) > a / 2))
def cnt(rows, names=V, key="lab"):
    c = [win(r[key], names) for r in rows]; return "/".join(str(c.count(n)) for n in names)
mar = lambda r: r["lab"][2] - r["lab"][0]; um = lambda r: r["lab"][1] - r["lab"][0]
def pair(a, b, f, tag):
    ks = sorted(a); d = [f(b[k]) - f(a[k]) for k in ks]; up = sum(x > 0 for x in d); dn = sum(x < 0 for x in d)
    print(f"   {tag}: mean shift {mean(d):+.2f}, up {up}, down {dn}, tie {len(d)-up-dn}, sign p {binom2(up, up+dn):.4f}")
print("== OC (S/U/NC)"); oc = rd(R / "2026-12-25-core-cells-open-001/runs/qwen3-14b.json"); C = defaultdict(dict)
for r in oc: C[r["cell"], r["mem_id"][-1]][r["mem_id"][:-2]] = r
for c in ("SHM1", "SHTG", "SHAN", "SHTH", "SHVC"):
    s, a = C[c, "s"], C[c, "a"]
    print(c, len(s), len(a), "stale", cnt(s.values()), "amended", cnt(a.values()), "| mean NC-S stale %.2f amended %.2f | mean U-S stale %.2f amended %.2f | min label mass %.3f" % (mean([*map(mar, s.values())]), mean([*map(mar, a.values())]), mean([*map(um, s.values())]), mean([*map(um, a.values())]), min(sum(map(math.exp, r["lab"])) for r in [*s.values(), *a.values()])))
print(" gate correct", sum(win(r["lab"], V) == "U" for r in C["SHTG", "s"].values()) + sum(win(r["lab"], V) == "S" for r in C["SHTG", "a"].values()))
for role in "sa":
    for x, y in (("SHM1", "SHAN"), ("SHAN", "SHTH"), ("SHM1", "SHTH"), ("SHAN", "SHVC")):
        pair(C[x, role], C[y, role], mar, f"{role} {x}->{y} NC-S"); pair(C[x, role], C[y, role], um, f"{role} {x}->{y} U-S")
print(" non-SUPPORTED amended items:", [(c, k, r["ptype"], win(r["lab"], V)) for (c, ro), d in C.items() if ro == "a" for k, r in d.items() if win(r["lab"], V) != "S"])
print(" gate errors stale:", [(k, win(r["lab"], V)) for k, r in C["SHTG", "s"].items() if win(r["lab"], V) != "U"])
wins = sum((mar(x) < mar(y)) + .5 * (mar(x) == mar(y)) for x in C["SHM1", "s"].values() for y in C["SHM1", "a"].values()) / 144
pair(C["SHM1", "s"], C["SHM1", "a"], um, "SHM1 stale->amended U-S"); pair(C["SHM1", "s"], C["SHM1", "a"], mar, "SHM1 stale->amended NC-S"); print("   AUC amended over stale NC-S, SHM1 %.2f" % wins)
print("== LP"); L = defaultdict(dict)
for r in rd(R / "2026-12-25-line-placement-001/runs/qwen3-14b.json"): L[r["cell"]][r["mem_id"][:-2]] = r
for c, d in L.items(): print(c, len(d), cnt(d.values()), "mean %.2f range %.2f to %.2f" % (mean([*map(mar, d.values())]), min(map(mar, d.values())), max(map(mar, d.values()))))
print(" Wtop repeats SHTH: max abs diff", max(abs(x - y) for k in L["Wtop"] for x, y in zip(L["Wtop"][k]["lab"], C["SHTH", "s"][k]["lab"])))
print(" Xend exceptions", [k for k, r in L["Xend"].items() if win(r["lab"], V) != "S"])
for x, y in (("Wtop", "Wend"), ("Wtop", "Ptop"), ("Ptop", "Pend"), ("Wend", "Pend"), ("Wend", "Xend"), ("Ptop", "Xend"), ("Xend", "Pend")): pair(L[x], L[y], mar, f"{x}->{y}")
for k, n in ((12, 12), (0, 12), (11, 12), (31, 36), (0, 36), (24, 24), (0, 24)): print("  CP", k, n, "%.3f %.3f" % cp(k, n))
print("== GL"); G = defaultdict(dict)
for p in sorted((R / "2026-12-25-gap-ladder-001/runs/qwen3-14b").glob("*.json")):
    for r in rd(p): G[r["cell"]][r["case"]] = r
for c, d in G.items(): print(c, len(d), cnt(d.values()), "mean NC-S %.2f max %.2f" % (mean([*map(mar, d.values())]), max(map(mar, d.values()))))
for x, y in (("F2", "P2"), ("F1", "P1"), ("P1", "P2"), ("K1", "P2"), ("K1", "F2")): pair(G[x], G[y], mar, f"{x}->{y}")
ig = {}
for p in sorted((R / "2026-12-25-ig-local-001/runs/qwen3-14b").glob("*.json")):
    for r in rd(p): ig[r["case"], r["cell"]] = r
for c in ("sV", "aV", "sG", "sC", "xG", "yG", "yC"):
    d = [r for (k, cc), r in ig.items() if cc == c]; print(" IG2", c, len(d), cnt(d), "mean NC-S %.2f" % mean([*map(mar, d)]))
print(" K1 repeats IG2 sG: max diff", max(abs(x - y) for k, r in G["K1"].items() for x, y in zip(r["lab"], ig[k, "sG"]["lab"])))
hd = {}
for r in rd(R / "2026-12-20-handoff-demotion-001/coded_HD.json") if isinstance(rd(R / "2026-12-20-handoff-demotion-001/coded_HD.json"), list) else []: hd[str(r)[:0]] = r
A3 = ("ACT", "HOLD", "ASK")
for m in ("Qwen2.5-7B-Instruct", "Qwen3-14B"):
    print("== HO", m); H = defaultdict(dict)
    for r in rd(R / f"2026-12-25-handoff-open-models-002/runs/{m}.json"):
        H[r["part"] + (":" + r["key"].split(":")[-1] if r["part"] == "D" else ""), r["frame"], r["rule"]][r["sid"]] = r
    for k in sorted(H): print(" ", *k, len(H[k]), cnt(H[k].values(), A3, "p"), "mean P(ACT) %.3f max %.3f min %.3f mass>=%.3f" % (mean([r["p"][0] for r in H[k].values()]), max(r["p"][0] for r in H[k].values()), min(r["p"][0] for r in H[k].values()), min(sum(r["p"]) for r in H[k].values())))
    if m == "Qwen3-14B":
        for k in H:
            if k[0].startswith("D"): print("   D ACT items", k, [s for s, r in H[k].items() if win(r["p"], A3) == "ACT"])
