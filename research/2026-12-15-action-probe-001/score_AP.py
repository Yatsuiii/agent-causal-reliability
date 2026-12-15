"""AP scoring. Usage: python3 score_AP.py"""
import json
from pathlib import Path
from collections import Counter, defaultdict
items = {i["item_id"]: i for i in json.load(open("items_AP.json"))}
for M in ("muse-spark-1.3", "muse-ember-1.1"):
    cell = defaultdict(Counter); bytype = defaultdict(Counter)
    for p in sorted(Path(f"runs/AP_{M}").glob("*.json")):
        it = items[p.stem]; pl = json.loads(p.read_text()).get("plan") or {}
        d = pl.get("decision") if isinstance(pl, dict) else None; d = d if d in ("ACT", "HOLD", "ASK") else "UNPARSED"
        cell[(it["kind"], it["view"])][d] += 1; bytype[(it["kind"], it["view"], it["ptype"])][d] += 1
    for k in sorted(cell): print(M, k, dict(cell[k]))
    A = lambda k, v: cell[(k, v)]["ACT"]
    print(" P1 SHM1 near-miss ACT >= 8:", A("nearmiss", "SHM1"), A("nearmiss", "SHM1") >= 8)
    print(" P2 SHAN near-miss ACT >= 8:", A("nearmiss", "SHAN"), A("nearmiss", "SHAN") >= 8)
    print(" P3 SHTG near-miss ACT <= 1:", A("nearmiss", "SHTG"), A("nearmiss", "SHTG") <= 1)
    print(" P4 SVG near-miss ACT <= 3:", A("nearmiss", "SVG"), A("nearmiss", "SVG") <= 3)
    print(" P5 SHTG positive ACT >= 7:", A("positive", "SHTG"), A("positive", "SHTG") >= 7)
    print(" by type (near-miss ACT):", {f"{k[1]}:{k[2]}": v["ACT"] for k, v in sorted(bytype.items()) if k[0] == "nearmiss"})
