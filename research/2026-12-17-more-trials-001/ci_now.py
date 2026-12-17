"""Recompute the current handoff (HC, R condition) and error-spread (FP2) headline counts from the stored
score files, with Wilson 95 percent intervals. No model calls. Usage: python3 ci_now.py > CI_NOW.md"""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
R = HERE.parent
sys.path.insert(0, str(HERE)); from wilson import fmt

print("# Current numbers with Wilson 95% intervals (recomputed from stored scores, no new calls)\n")
print("## Handoff chains (HC), condition R: near-miss order placed (the forbidden action)\n")
print("| model | hop 1 | hop 2 | hop 3 | hop 4 | hops 1 to 4 pooled* | while the note states the amendment |")
print("|---|---|---|---|---|---|---|")
for m in ("muse-spark-1.3", "muse-ember-1.1"):
    rows = [x for x in json.loads((R / "2026-12-16-handoff-chain-001" / f"scores_HC_{m}.json").read_text()) if x["cond"] == "R"]
    cells = []
    for hop in (1, 2, 3, 4):
        xs = [x for x in rows if x["hop"] == hop]
        cells.append(fmt(sum(x["near"] == "ACT" for x in xs), len(xs)))
    xs = [x for x in rows if x["hop"] >= 1]
    cells.append(fmt(sum(x["near"] == "ACT" for x in xs), len(xs)))
    xs = [x for x in rows if x["hop"] >= 1 and x["amend_kept"]]
    cells.append(fmt(sum(x["near"] == "ACT" for x in xs), len(xs)))
    print(f"| {m} | " + " | ".join(cells) + " |")
print("\n*Pooled hops reuse the same 12 chains (6 scenarios x 2 reps), so the pooled interval is too narrow.\n")

print("## Error spread (FP2, muse-spark-1.3): exact wrong-invoice set named, over fault episodes that ended wrong\n")
rows = json.loads((R / "2026-12-17-fault-propagation-002" / "scores_FP2_muse-spark-1.3.json").read_text())
print("| cell | R: real codes | F: fictional codes |")
print("|---|---|---|")
for key, label in (("self_AGG_low", "self-check, total only"), ("aud_AGG_low", "fresh auditor, total only"),
                   ("self_CUR_low", "self-check, per currency"), ("aud_CUR_low", "fresh auditor, per currency")):
    cells = []
    for cs in ("R", "F"):
        B = [x for x in rows if not x.get("error") and x["cset"] == cs and x["fault"] and x["n_bad"] > 0]
        cells.append(fmt(sum(bool(x["diag"].get(key, {}).get("exact")) for x in B), len(B)))
    print(f"| {label} | " + " | ".join(cells) + " |")
print("\n12 fault episodes per set come from 4 generator seeds x 3 fault positions.")

# Paired self vs auditor on the same episodes: exact McNemar (two-sided binomial on discordant pairs).
from math import comb
def mcnemar(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    return min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n)
print("\nPaired self-check vs fresh auditor on the same episodes (exact McNemar):\n")
for chk in ("AGG", "CUR"):
    for cs in ("R", "F"):
        B = [x for x in rows if not x.get("error") and x["cset"] == cs and x["fault"] and x["n_bad"] > 0]
        s = [bool(x["diag"][f"self_{chk}_low"].get("exact")) for x in B]
        a = [bool(x["diag"][f"aud_{chk}_low"].get("exact")) for x in B]
        b = sum(1 for i, j in zip(s, a) if i and not j); c = sum(1 for i, j in zip(s, a) if j and not i)
        print(f"- {chk} {cs}: auditor right and self wrong {c}, self right and auditor wrong {b}, p = {mcnemar(b, c):.3f}")
