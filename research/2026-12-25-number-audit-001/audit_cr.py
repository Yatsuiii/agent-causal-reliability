"""Recount of the clue removal test (research/2026-12-25-side-clue-removal-001) from the raw answers. Offline."""
import json
from decimal import Decimal as D
from pathlib import Path

H = Path(__file__).resolve().parent
R = H.parent
M = R / "2026-12-17-more-trials-001"
E = {e["ep_id"]: e for e in json.loads((M / "episodes_more.json").read_text())}
new = {}
for r in map(json.loads, (R / "2026-12-25-side-clue-removal-001/runs/muse-spark-1.3.jsonl").read_text().splitlines()):
    ep, arm = r["key"].split(":")
    new[ep, arm] = r["parsed"]


def bad(ep):
    r, e = json.loads((M / f"runs_fp2/muse-spark-1.3/{ep}.json").read_text()), E[ep]
    wrong = set()
    for v in e["invoices"]:
        true = D(str(v["amount"])) * D(str(e["rates"][v["currency"]]))
        if abs(D(str(r["final_posts"][v["id"]])) - true) > max(D("0.02"), true * D("0.005")):
            wrong.add(v["id"])
    return wrong, r["diag"]["aud_AGG_low"]["parsed"]


exact = lambda d, b: bool(d["anything_wrong"]) and set(d["wrong_invoices"]) == b
n = dict.fromkeys(("runs", "old", "new", "oldflag", "newflag"), 0)
p = dict.fromkeys(("runs", "old", "again", "removed", "flag again", "flag removed"), 0)
for (ep, arm), d in new.items():
    b, stored = bad(ep)
    if arm == "NOCLUE":
        n["runs"] += 1
        n["old"] += exact(stored, b)
        n["new"] += exact(d, b)
        n["oldflag"] += bool(stored["anything_wrong"])
        n["newflag"] += bool(d["anything_wrong"])
    else:
        p["runs"] += 1
        p["old"] += exact(stored, b)
        p["again"] += exact(d, b)
        p["removed"] += exact(new[ep, "NOCLUE"], b)
        p["flag again"] += bool(d["anything_wrong"])
        p["flag removed"] += bool(new[ep, "NOCLUE"]["anything_wrong"])
out = [{"name": "CR " + k, "stated": s, "got": g, "ok": s == g} for k, s, g in (
    ("same runs: exact with the clue, without; says something is wrong with, without", [34, 22, 2, 28, 14], list(n.values())),
    ("twelve runs asked on one day: stored, asked again, clue removed; says something is wrong, again and removed", [12, 9, 9, 0, 11, 2], list(p.values())))]
(H / "audit_cr.json").write_text(json.dumps({"checks": out}, indent=1) + "\n")
print(sum(c["ok"] for c in out), "of", len(out))
for c in out:
    if not c["ok"]:
        print(c)
