"""Post hoc: where is the faulty currency in the lookup order in the FP2 and MT fault runs, and does the auditor's hit rate depend on it? Total-only, low effort.
Usage: python3 position_check.py"""
import sys, json
from pathlib import Path
from collections import Counter
R = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(R / "2026-12-21-fp-miss-anatomy-001"))
from code_FPM import RUNS, EPS, E
C = Counter()
for p in RUNS:
    r = json.loads(p.read_text()); ep = EPS[r["ep_id"]]
    if "log" not in r or not ep["fault"]: continue
    truth = {v["id"]: E.true_usd(ep, v) for v in ep["invoices"]}; cur = {v["id"]: v["currency"] for v in ep["invoices"]}
    bad = {cur[i] for i in truth if abs(r["final_posts"].get(i, 0) - truth[i]) > max(0.02, 0.005 * truth[i])}
    if len(bad) != 1: C["skipped, not exactly one wrong currency"] += 1; continue
    order = list(dict.fromkeys(cur.values())); k = order.index(next(iter(bad))); where = "first" if k == 0 else "last" if k == len(order) - 1 else "middle"
    C["faulty currency " + where] += 1
    for role in ("self_AGG_low", "aud_AGG_low"):
        w = (r["diag"][role].get("parsed") or {}).get("wrong_invoices") or []
        C[f"{role} {ep['cset']} {where}: right currency", {cur[i] for i in w if i in cur} == bad] += 1
for k in sorted(C, key=str): print(k, C[k])
