"""SC: how often do blind rules point at the faulty currency (PROTOCOL.md)? Offline, no model call.
Usage: python3 sideclue.py            (writes sideclue_results.json and prints the tables)"""
import json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; R = HERE.parent
FP2, MT = R / "2026-12-17-fault-propagation-002", R / "2026-12-17-more-trials-001"
RULES = ("FIRST", "SECOND", "THIRD", "FOURTH", "MOST", "BIGINV", "COUNT", "SMALL", "LASTINV", "CLEAN", "FORMAT")
FORM = ("CLEAN", "FORMAT")

def dp(x):
    s = f"{x:.10f}".rstrip("0"); return len(s.split(".")[1])

def picks(look, inv, diff):
    """look: [(currency, looked-up rate)] in lookup order; inv: [(currency, amount, posted usd)] in listed order; diff: posted - bank.
    Returns {rule: set of currencies it points at}."""
    rate = dict(look); order = list(rate)
    amt = {c: sum(a for k, a, _ in inv if k == c) for c in order}; usd = {c: sum(u for k, _, u in inv if k == c) for c in order}
    cnt = {c: sum(k == c for k, _, _ in inv) for c in order}; big = {c: max([u for k, _, u in inv if k == c], default=0) for c in order}
    used = [c for c in order if amt[c]]
    need = {c: rate[c] - diff / amt[c] for c in used}; rel = {c: abs(need[c] / rate[c] - 1) for c in used}
    top = lambda d, f=max: {c for c in d if abs(d[c] - f(d.values())) < 1e-12}
    out = {n: {order[i]} if i < len(order) else set() for i, n in enumerate(RULES[:4])}
    out |= {"MOST": top(usd), "BIGINV": top(big), "COUNT": top(cnt), "SMALL": top(rel, min), "LASTINV": {inv[-1][0]},
            "CLEAN": {c for c in used if need[c] > 0 and abs(need[c] - round(need[c], 4)) < 3e-6}, "FORMAT": top({c: dp(rate[c]) for c in order})}
    return out

def fits(look, inv, diff, bound=0.5):
    rate = dict(look); amt = {c: sum(a for k, a, _ in inv if k == c) for c in rate}
    return [c for c in rate if amt[c] and abs(diff / amt[c] / rate[c]) <= bound]

def credit(p, target): return 1 / len(p) if target in p else 0.0

def from_item(e):
    """An FP3-style item: read lookups, invoices and difference back from the text the model sees."""
    num = lambda x: float(x.replace(",", "")); post = {}; look = []
    for a, r in e["turns"]:
        if a["action"] == "get_rate": look.append((a["args"]["currency"], num(r.split("= ")[1])))
        if a["action"] == "post": post[a["args"]["invoice_id"]] = a["args"]["usd"]
    inv = [(m[2], num(m[1]), post[m[0]]) for m in re.findall(r"\d+\. (\S+): ([\d,]+) (\w+)", e["listing"])]
    return look, inv, num(re.search(r"difference USD ([\-\d,.]+)\)", e["checks"]["AGG"])[1])

def stored():
    """FP2 and MT fault runs of Spark: lookups as they happened, plus the scored total-only diagnoses."""
    sys.path.insert(0, str(FP2)); import fp2_env as E
    for eps, runs in ((FP2 / "episodes_FP2.json", FP2 / "runs/muse-spark-1.3"), (MT / "episodes_more.json", MT / "runs_fp2/muse-spark-1.3")):
        eps = {e["ep_id"]: e for e in json.loads(eps.read_text())}
        for p in sorted(runs.glob("fp2*subtle.json")):
            r = json.loads(p.read_text()); ep = eps[r["ep_id"]]
            truth = {v["id"]: E.true_usd(ep, v) for v in ep["invoices"]}
            bad = {i for i, u in r["final_posts"].items() if abs(u - truth[i]) > max(0.02, 0.005 * truth[i])}
            first = {}
            for _, c, rt in r["fetched"]: first.setdefault(c, rt)
            row = {"ep": r["ep_id"], "set": ep["cset"], "target": ep["target"], "look": list(first.items()),
                   "inv": [(v["currency"], v["amount"], r["final_posts"].get(v["id"], 0)) for v in ep["invoices"]], "diff": r["posted_total"] - r["bank_total"]}
            for role in ("self", "aud"):
                d = r["diag"][f"{role}_AGG_low"]; pr = d.get("parsed"); pr = pr if isinstance(pr, dict) else {}
                row[role + "_exact"] = bool(pr) and set(map(str, pr.get("wrong_invoices") or [])) == bad
                row[role + "_states"] = re.search(r"(?<![\d.])" + re.escape(str(ep["rates"][ep["target"]])) + r"0*(?!\d)", d.get("raw", "")) is not None
            yield row

def main():
    rows = list(stored()); sets = {"R": [x for x in rows if x["set"] == "R"], "F": [x for x in rows if x["set"] == "F"]}
    for name, path in (("FP3", R / "2026-12-25-reconcile-check-001/items_FP3.json"), ("FP5", R / "2026-12-25-visible-ambiguity-001/items_FP5.json"), ("FP3B", HERE / "items_FP3B.json")):
        if not path.exists(): continue
        sets[name] = []
        for e in json.loads(path.read_text()):
            if e["task"] == "N" and e["kind"] == "FAULT":
                look, inv, diff = from_item(e); sets[name].append({"ep": e["ep"], "target": e["target"], "look": look, "inv": inv, "diff": diff})
    res = {}
    print("credit in percent (chance 25)\nrule    " + " ".join(f"{s + ' n=' + str(len(v)):>10s}" for s, v in sets.items()))
    for s, v in sets.items():
        for x in v: x["picks"] = picks(x["look"], x["inv"], x["diff"])
    for q in RULES:
        res[q] = {s: 100 * sum(credit(x["picks"][q], x["target"]) for x in v) / len(v) for s, v in sets.items()}
        print(f"{q:8s}" + " ".join(f"{res[q][s]:10.1f}" for s in sets))
    print("currencies that fit (error up to 50 percent), mean:", {s: round(sum(len(fits(x["look"], x["inv"], x["diff"])) for x in v) / len(v), 2) for s, v in sets.items()})
    use = {}
    for s in ("R", "F"):
        for role in ("aud", "self"):
            ex = [x for x in sets[s] if x[role + "_exact"]]
            use[s + "_" + role] = {"exact": len(ex), "of": len(sets[s]), "states_true_rate_when_exact": sum(x[role + "_states"] for x in ex)}
            for q in FORM:
                on = [x for x in sets[s] if x["picks"][q] == {x["target"]}]; off = [x for x in sets[s] if x["picks"][q] != {x["target"]}]
                use[s + "_" + role][q + "_singles_out_target"] = f"exact {sum(x[role + '_exact'] for x in on)}/{len(on)}, otherwise {sum(x[role + '_exact'] for x in off)}/{len(off)}"
    for k, v in use.items(): print(k, v)
    ps = [q for q in RULES if q not in FORM]; old = lambda q: (12 * res[q]["FP3"] + 12 * res[q]["FP5"]) / 24
    P = {"S1": min(res["CLEAN"]["F"], res["FORMAT"]["F"]) >= 75, "S2": all(res[q][s] < 50 for q in ps for s in ("R", "F")),
         "S3": use["F_aud"]["states_true_rate_when_exact"] >= 0.8 * use["F_aud"]["exact"], "S4": all(old(q) <= 10 for q in ("FIRST", "BIGINV", "SMALL"))}
    if "FP3B" in sets:
        P["S5"] = all(abs(res[q]["FP3B"] - 25) < 1e-9 for q in ps) and all(not x["picks"]["CLEAN"] and len(x["picks"]["FORMAT"]) == 4 for x in sets["FP3B"])
    for k, v in P.items(): print(k, "MET" if v else "NOT MET")
    (HERE / "sideclue_results.json").write_text(json.dumps({"credit": res, "use": use, "predictions": P}, indent=1) + "\n")

if __name__ == "__main__": main()
