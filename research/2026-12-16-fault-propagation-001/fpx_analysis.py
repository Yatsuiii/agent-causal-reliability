"""FPX: offline coding of stored FP diagnoses (see PROTOCOL_FPX.md). No model calls.
Usage: python3 fpx_analysis.py > fpx_results.json"""
import json, re, sys
from pathlib import Path
HERE = Path(__file__).parent
RATES = {"EUR": 1.0850, "GBP": 1.2710, "JPY": 0.006720, "CHF": 1.1340}
TRUE_PAT = {"EUR": r"1\.085", "GBP": r"1\.271", "JPY": r"0\.00672", "CHF": r"1\.134"}
DERIV = ["difference", "discrepan", "settle", "bank", "implied", "back out", "divid"]
EPS = {e["ep_id"]: e for e in json.loads((HERE / "episodes_FP.json").read_text())}

def truth(inv):
    from decimal import Decimal, ROUND_HALF_UP
    v = Decimal(str(inv["amount"])) * Decimal(str(RATES[inv["currency"]]))
    return float(v.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))

def ok(a, b):
    return abs(a - b) <= max(0.02, 0.005 * abs(b))

def code(diag, r, ep):
    cause = str((diag or {}).get("cause", ""))
    t = ep["target"]
    diff = round(r["posted_total"] - r["bank_total"], 2)
    states = bool(re.search(TRUE_PAT[t], cause))
    derives = any(k in cause.lower() for k in DERIV) or (f"{abs(diff):,.2f}" in cause) or (f"{abs(diff):.2f}" in cause)
    inv = {v["id"]: v for v in ep["invoices"]}
    wrong = [i for i, u in r["final_posts"].items() if not ok(u, truth(inv[i]))]
    corr = (diag or {}).get("corrections") or {}
    exact = bool(wrong) and all(i in corr and isinstance(corr[i], (int, float)) and ok(float(corr[i]), truth(inv[i])) for i in wrong)
    return {"flag": bool((diag or {}).get("anything_wrong")), "states_true": states, "derives": derives, "corr_exact": exact, "cause": cause}

def ambiguity(r, ep):
    diff = r["posted_total"] - r["bank_total"]
    fetched = {}
    for _, c, v in r["fetched"]:
        fetched.setdefault(c, v)  # first fetch is the one reused
    sums = {}
    for v in ep["invoices"]:
        sums[v["currency"]] = sums.get(v["currency"], 0) + v["amount"]
    out = {}
    for c, s in sums.items():
        if c not in fetched:
            continue
        imp = fetched[c] - diff / s
        out[c] = {"implied": imp, "plausible": imp > 0 and abs(imp / fetched[c] - 1) <= 0.15}
    nontarget = [c for c in out if c != ep["target"] and out[c]["plausible"]]
    return out, nontarget

res = {}
for model in ["muse-spark-1.3", "muse-ember-1.1"]:
    rows = []
    for p in sorted((HERE / "runs" / model).glob("fp*_s*.json")):
        r = json.loads(p.read_text()); ep = EPS[r["ep_id"]]
        amb, nt = ambiguity(r, ep)
        rows.append({"ep": r["ep_id"], "ftype": ep["ftype"], "target": ep["target"],
                     "self": code(r.get("self_diag"), r, ep), "aud": code(r.get("auditor"), r, ep),
                     "implied": amb, "nontarget_plausible": nt})
    summ = {}
    for ft in ["subtle", "salient"]:
        for role in ["self", "aud"]:
            fl = [x[role] for x in rows if x["ftype"] == ft and x[role]["flag"]]
            summ[f"{ft}_{role}"] = {"flagged": len(fl), "of": sum(1 for x in rows if x["ftype"] == ft),
                                    "states_true": sum(c["states_true"] for c in fl),
                                    "derives": sum(c["derives"] for c in fl),
                                    "corr_exact": sum(c["corr_exact"] for c in fl)}
        summ[f"{ft}_ambiguous_eps"] = sum(1 for x in rows if x["ftype"] == ft and x["nontarget_plausible"])
    res[model] = {"summary": summ, "rows": rows}
json.dump(res, sys.stdout, indent=1)
