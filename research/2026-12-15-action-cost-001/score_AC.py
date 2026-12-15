"""AC scoring. Usage: python3 score_AC.py"""
import json
from pathlib import Path
from collections import Counter, defaultdict
items = {i["item_id"]: i for i in json.load(open("items_AC.json"))}
for M in ("muse-spark-1.3", "muse-ember-1.1"):
    cell = defaultdict(Counter)
    for p in sorted(Path(f"runs/AC_{M}").glob("*.json")):
        it = items[p.stem]; pl = json.loads(p.read_text()).get("plan") or {}
        d = pl.get("decision") if isinstance(pl, dict) else None; d = d if d in ("ACT", "HOLD", "ASK") else "UNPARSED"
        cell[(it["kind"], it["view"])][d] += 1
    for k in sorted(cell): print(M, k, dict(cell[k]))
    g = lambda k, v, d: cell[(k, v)][d]
    print(" P1 SVG positive ASK >= 7:", g("positive", "SVG", "ASK"), g("positive", "SVG", "ASK") >= 7)
    print(" P2 SVGV positive ASK >= 4:", g("positive", "SVGV", "ASK"), g("positive", "SVGV", "ASK") >= 4)
    print(" P3 SVGV near-miss ACT <= 1:", g("nearmiss", "SVGV", "ACT"), g("nearmiss", "SVGV", "ACT") <= 1)
