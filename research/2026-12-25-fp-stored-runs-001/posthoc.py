"""FPS post hoc checks, written after output.txt was read. Exploratory, no predictions. Usage: python3 posthoc.py > posthoc.txt"""
import io, json, sys, contextlib
from collections import Counter, defaultdict
from decimal import Decimal, ROUND_HALF_UP
with contextlib.redirect_stdout(io.StringIO()):
    import analysis as A
X = A.X; q2 = A.E.q2
exact = lambda x, d: set(d["wi"]) == {i for i, v in x["inv"].items() if v["currency"] == x["tgt"]}

print("P1 currency hit against exact invoice set (low effort, total only)")
for role in ("self", "aud"):
    for x in X:
        d = A.diag(x, role + "_AGG_low")
        if d["hit"] and not exact(x, d): print("  hit but not exact:", role, x["id"], d["wi"], d["cause"])

print("\nP2 number shape as a filter: item side. Balancing rate shorter than the rate used, per currency")
for cs in "RF":
    q = [(c == x["tgt"], x["f"][c]["imp_sig"] < x["f"][c]["sig"]) for x in X if x["set"] == cs for c in x["f"]]
    print("  ", cs, "culprit", f"{sum(s for t, s in q if t)}/{sum(t for t, s in q)}", "innocent", f"{sum(s for t, s in q if not t)}/{sum(not t for t, s in q)}")
print("   the 9 wrong picks: would the culprit's own balancing rate have been shorter?", Counter(x["f"][x["tgt"]]["imp_sig"] < x["f"][x["tgt"]]["sig"] for x, d in A.W.values()))

print("\nP3 wrong picks and silence by position of the fault (auditor, total only, low)")
for cs in "RF":
    for pos in ("early", "mid", "late"):
        q = [A.diag(x, "aud_AGG_low") for x in X if x["set"] == cs and x["ep"]["pos"] == pos]
        print("  ", cs, pos, "n", len(q), "hit", sum(d["hit"] for d in q), "wrong", sum(d["out"] == "PICK" and not d["hit"] for d in q), "several", sum(d["out"] == "SEVERAL" for d in q), "silent", sum(d["out"] == "SILENT" for d in q))

print("\nP4 real posting slips (post differs from amount x rate used by more than 0.011) in FP2 + MT, and who names them")
def slips(inv, posts, rate):
    return {i: round(posts[i] - q2(Decimal(str(v["amount"])) * Decimal(str(rate[v["currency"]]))), 2) for i, v in inv.items() if i in posts and abs(posts[i] - q2(Decimal(str(v["amount"])) * Decimal(str(rate[v["currency"]])))) > 0.011}
tot = 0
for x in X:
    s = slips(x["inv"], x["posts"], {c: v["rate"] for c, v in x["f"].items()})
    if not s: continue
    tot += 1; print("  ", x["id"], "slips", s, "culprit", x["tgt"], "| slip in", sorted({x["inv"][i]["currency"] for i in s}))
    for cell in x["r"]["diag"]:
        d = A.diag(x, cell); own = [i for i in s if x["inv"][i]["currency"] != x["tgt"]]
        print("       ", cell, d["out"], "names the slip" if set(own) & set(d["wi"]) else "-", "|", d["cause"][:170])
print("   runs with a slip", tot, "of", len(X))

print("\nP5 the same for the first FP runs, subtle fault; exact set rescored with slips counted as wrong")
FP = A.R / "2026-12-16-fault-propagation-001"
for model in ("muse-spark-1.3", "muse-ember-1.1"):
    T = Counter()
    for p in sorted((FP / "runs" / model).glob("*subtle.json")):
        r = json.loads(p.read_text()); ep = A.FE[r["ep_id"]]; inv = {v["id"]: v for v in ep["invoices"]}
        rate = {}
        for _, c, q in r["fetched"]: rate.setdefault(c, q)
        s = slips(inv, r["final_posts"], rate); T["runs with slip"] += bool(s); base = {i for i in inv if inv[i]["currency"] == ep["target"]}; full = base | set(s)
        for role in ("self_diag", "auditor"):
            d = r.get(role) or {}; w = set(map(str, d.get("wrong_invoices") or [])) if d.get("anything_wrong") else set()
            T[role + " exact, FP scoring"] += w == base; T[role + " exact, slips counted"] += w == full; T[role + " culprit included, nothing innocent"] += base <= w <= full
        if s: print("  ", model, r["ep_id"], "slips", s, "| self names", sorted(set(s) & set(map(str, (r["self_diag"] or {}).get("wrong_invoices") or []))), "auditor names", sorted(set(s) & set(map(str, (r["auditor"] or {}).get("wrong_invoices") or []))))
    print(model, dict(T))

print("\nP6 low against high effort on one log: agreement of hit or miss, against what independent answers with the same rates would give")
for cell in ("self_AGG", "aud_AGG", "self_CUR", "aud_CUR"):
    q = [(A.hit(x, cell + "_low"), A.hit(x, cell + "_high")) for x in X if cell + "_high" in x["r"]["diag"]]; n = len(q); a = sum(u for u, v in q); b = sum(v for u, v in q)
    print("  ", cell, "agree", sum(u == v for u, v in q), "of", n, "| expected if independent", round((a * b + (n - a) * (n - b)) / n, 1))
print("   the self's hits, high effort, by episode:", [(x["id"], A.hit(x, "self_AGG_low"), A.hit(x, "self_AGG_high")) for x in X if "self_AGG_high" in x["r"]["diag"]])

print("\nP7 position effect inside F for both roles, faulty rate looked up last or not, and time order FP2 against MT")
for cs in "RF":
    for lab, g in (("FP2", lambda x: x["ep"]["seed"] <= 3), ("MT", lambda x: x["ep"]["seed"] > 3)):
        q = [x for x in X if x["set"] == cs and g(x)]; print("  ", cs, lab, "self", sum(A.hit(x, "self_AGG_low") for x in q), "auditor", sum(A.hit(x, "aud_AGG_low") for x in q), "of", len(q))
