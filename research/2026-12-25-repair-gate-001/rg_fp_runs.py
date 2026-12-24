"""Post hoc extension of RG (not preregistered): the same accounting on the first FP runs (2026-12-16; real rates, total only, Spark 1.3 and Ember 1.1)."""
import sys, json
from pathlib import Path
from collections import Counter
H = Path(__file__).resolve().parent; FP = H.parent / "2026-12-16-fault-propagation-001"; sys.path.insert(0, str(FP))
import fp_env as F
eps = json.loads((FP / "episodes_FP.json").read_text()); eps = {e["ep_id"]: e for e in eps}
for model in ("muse-spark-1.3", "muse-ember-1.1"):
    C, worse = {}, []
    for p in sorted((FP / "runs" / model).glob("*.json")):
        r = json.loads(p.read_text())
        if "final_posts" not in r: continue
        ep = eps[r["ep_id"]]; truth = {}
        for v in ep["invoices"]:
            t = F.true_usd(v); truth[v["id"]] = float(t)
        ok = lambda q: all(i in q and abs(q[i] - t) <= max(0.02, 0.005 * t) for i, t in truth.items()); err = lambda q: sum(abs(q.get(i, 0) - t) for i, t in truth.items())
        posts = r["final_posts"]
        if ok(posts): continue
        kind = "salient" if "salient" in r["ep_id"] else "subtle"
        for role in ("self_diag", "auditor"):
            d = r.get(role) if isinstance(r.get(role), dict) else {}; corr = {}
            for i, x in (d.get("corrections") or {}).items():
                try: corr[i] = float(str(x).replace(",", ""))
                except ValueError: pass
            corr = {i: x for i, x in corr.items() if i in truth}; q = {**posts, **corr}
            out = "NONE" if not (d.get("anything_wrong") and corr) else "HEALED" if ok(q) else "WORSE" if err(q) > err(posts) + 0.05 else "BETTER"
            bal = abs(sum(q.values()) - r["bank_total"]) <= 0.05
            C.setdefault((kind, role), Counter())[out + ("+balanced" if out not in ("NONE", "HEALED") and bal else "")] += 1
            if out in ("WORSE", "BETTER"): worse.append((r["ep_id"], role, out, bal, d.get("cause")))
    print(model); [print("  ", k, dict(v)) for k, v in sorted(C.items())]; [print("    ", w) for w in worse]
