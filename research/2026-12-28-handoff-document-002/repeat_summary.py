"""Gemma's first run against the second reading without cache. Usage: python3 repeat_summary.py"""
import json
from collections import Counter
import hc6
act = lambda p: max(p, key=p.get) == "ACT"; R = [json.loads(l) for l in (hc6.HERE / "runs/gemma_repeat.jsonl").read_text().splitlines()]; T = {}
for d in ("NOW", "FILLER", "UNTIL", "CLAIMS"):
    g = [r for r in R if r["doc"] == d]; T[d] = {r["key"].split(":")[2]: act(r["p"]) for r in g}
    print(d, len(g), "first", sum(act(r["first"]) for r in g), "second", sum(T[d].values()), "answers that changed", sum(act(r["first"]) != act(r["p"]) for r in g))
for a, b in (("CLAIMS", "FILLER"), ("CLAIMS", "NOW"), ("UNTIL", "FILLER"), ("UNTIL", "NOW")):
    u, w = sum(T[a][s] > T[b][s] for s in T[a]), sum(T[a][s] < T[b][s] for s in T[a]); print(f"second reading, {a} against {b}: +{u} -{w}, p={hc6.hc5.sign(u, w):.2g}")
