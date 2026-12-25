"""Independent recount of the number-form clue in the FP2 and MT one-total runs (Spark), with code that shares nothing with sideclue.py.
Decimal arithmetic. For each currency: the rate that alone would explain the bank difference, and whether a rate with at most 4 decimals
explains the bank's total to within 2 cents. sideclue.py asks instead whether the needed rate lies within 3e-6 of such a number; the two
rules agree on 87 of 96 runs, both give 43 of 48 for invented rates, and 32 against 29 of 48 for real ones."""
import json
from decimal import ROUND_HALF_UP, Decimal as D
from pathlib import Path

H = Path(__file__).resolve().parent
R = H.parent
SETS = [("2026-12-17-fault-propagation-002/episodes_FP2.json", "2026-12-17-fault-propagation-002/runs/muse-spark-1.3"),
        ("2026-12-17-more-trials-001/episodes_more.json", "2026-12-17-more-trials-001/runs_fp2/muse-spark-1.3")]


def cents(x):
    return x.quantize(D("0.01"), rounding=ROUND_HALF_UP)


def explains(cur, inv, posted, gap):
    """The 4-decimal rate nearest to the needed one, if it reproduces the bank total to within 2 cents."""
    amount = sum(D(str(v["amount"])) for v in inv if v["currency"] == cur)
    old = sum(posted[v["id"]] for v in inv if v["currency"] == cur)
    if not amount or old - gap <= 0:
        return False
    rate = ((old - gap) / amount).quantize(D("0.0001"))
    new = sum(cents(D(str(v["amount"])) * rate) for v in inv if v["currency"] == cur)
    return abs(new - (old - gap)) <= D("0.02")


rows = []
for eps, runs in SETS:
    E = {e["ep_id"]: e for e in json.loads((R / eps).read_text())}
    for p in sorted((R / runs).glob("fp2*subtle.json")):
        r = json.loads(p.read_text())
        e = E[r["ep_id"]]
        inv = e["invoices"]
        posted = {i: D(str(u)) for i, u in r["final_posts"].items()}
        gap = D(str(r["posted_total"])) - D(str(r["bank_total"]))
        clean = {c for c in {v["currency"] for v in inv} if explains(c, inv, posted, gap)}
        bad = {v["id"] for v in inv if abs(posted[v["id"]] - cents(D(str(v["amount"])) * D(str(e["rates"][v["currency"]])))) > max(D("0.02"), D("0.005") * posted[v["id"]])}
        hit = {}
        for role in ("self", "aud"):
            d = r["diag"][f"{role}_AGG_low"].get("parsed")
            hit[role] = isinstance(d, dict) and set(map(str, d.get("wrong_invoices") or [])) == bad
        rows.append((e["cset"], clean == {e["target"]}, hit))

out = []
for s, name, n, aud in (("F", "invented", [43, 5], [26, 4]), ("R", "real", [32, 16], None)):
    g = [[h for c, on, h in rows if c == s and on == flag] for flag in (True, False)]
    out.append((f"{name} rates: clue singles out the culprit, does not", n, [len(x) for x in g]))
    if aud:
        out.append((f"{name} rates: auditor exact with the clue, without", aud, [sum(h["aud"] for h in x) for x in g]))
out = [{"name": "SC " + n, "stated": s, "got": g, "ok": s == g} for n, s, g in out]
(H / "audit_sc.json").write_text(json.dumps({"checks": out}, indent=1) + "\n")
print(sum(c["ok"] for c in out), "of", len(out))
for c in out:
    if not c["ok"]:
        print(c)
