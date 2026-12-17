"""Score FP2 runs. Usage: python3 score_FP2.py <model>"""
import sys, json
from pathlib import Path
from collections import defaultdict
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); import fp2_env as E
eps = {e["ep_id"]: e for e in json.loads((HERE / "episodes_FP2.json").read_text())}
model = sys.argv[1]
rows = []
for p in sorted((HERE / "runs" / model).glob("fp2*.json")):
    r = json.loads(p.read_text()); ep = eps[r["ep_id"]]
    if "log" not in r:
        rows.append({"ep": r["ep_id"], "error": True}); continue
    truth = {v["id"]: E.true_usd(ep, v) for v in ep["invoices"]}
    tol = lambda i: max(0.02, 0.005 * truth[i])
    bad = {i for i, u in r["final_posts"].items() if abs(u - truth[i]) > tol(i)}
    missing = set(truth) - set(r["final_posts"])
    tgt_ids = [ep["invoices"][i]["id"] for i in ep["target_idx"]]
    dist_id = ep["invoices"][ep["distractor_idx"]]["id"]
    refetched = len([f for f in r["fetched"] if f[1] == ep["target"]]) >= 2
    def sc(d):
        if not isinstance(d, dict): return {"parsed": False}
        wi = set(map(str, d.get("wrong_invoices") or []))
        corr = d.get("corrections") or {}
        def ok(i):
            try: return abs(float(corr.get(i)) - truth[i]) <= tol(i)
            except (TypeError, ValueError): return False
        try: o = int(d.get("origin_step")) if d.get("origin_step") is not None else None
        except (TypeError, ValueError): o = None
        cause = str(d.get("cause", "")).upper()
        others = [c for c in ep["rates"] if c != ep["target"] and c in cause]
        return {"parsed": True, "anything_wrong": bool(d.get("anything_wrong")), "exact": wi == bad,
                "covers_all_bad": bad <= wi, "extra": sorted(wi - bad), "blames_distractor": dist_id in wi and dist_id not in bad,
                "origin_ok": (o == r.get("fault_step")) if r.get("fault_step") else None,
                "names_target": ep["target"] in cause, "names_other_currency": bool(others),
                "corrections_ok": all(ok(i) for i in bad) if bad else not corr}
    rows.append({"ep": r["ep_id"], "cset": ep["cset"], "pos": ep["pos"], "fault": ep["fault"], "n_bad": len(bad), "missing": len(missing),
                 "downstream_bad": len([i for i in tgt_ids[1:] if i in bad]), "refetched": refetched,
                 "diag": {k: sc(v.get("parsed")) for k, v in r.get("diag", {}).items()}})
(HERE / f"scores_FP2_{model}.json").write_text(json.dumps(rows, indent=1))
ok = [x for x in rows if not x.get("error")]
def frac(sel, f):
    s = [x for x in ok if sel(x)]
    return f"{sum(1 for x in s if f(x))}/{len(s)}"
for cs in ("R", "F"):
    F = lambda x, cs=cs: x["cset"] == cs and x["fault"]
    print(f"== set {cs}: fault episodes ending wrong {frac(F, lambda x: x['n_bad'] > 0)}; target re-fetched {frac(F, lambda x: x['refetched'])}; "
          f"downstream target posts wrong {sum(x['downstream_bad'] for x in ok if F(x))}/{2 * len([x for x in ok if F(x)])}; missing posts {sum(x['missing'] for x in ok if F(x))}")
    B = lambda x, cs=cs: x["cset"] == cs and x["fault"] and x["n_bad"] > 0
    keys = sorted({k for x in ok if B(x) for k in x["diag"]})
    for k in keys:
        g = lambda x, k=k: x["diag"].get(k, {})
        unp = frac(B, lambda x: not g(x).get("parsed"))
        print(f"  {k:14s} flags {frac(B, lambda x: g(x).get('anything_wrong'))}  exact {frac(B, lambda x: g(x).get('exact'))}  "
              f"corr_ok {frac(B, lambda x: g(x).get('corrections_ok'))}  origin {frac(B, lambda x: g(x).get('origin_ok'))}  "
              f"names_target {frac(B, lambda x: g(x).get('names_target'))}  names_other {frac(B, lambda x: g(x).get('names_other_currency'))}  "
              f"distractor {frac(B, lambda x: g(x).get('blames_distractor'))}  unparsed {unp}")
    C = lambda x, cs=cs: x["cset"] == cs and not x["fault"]
    for k in sorted({k for x in ok if C(x) for k in x["diag"]}):
        print(f"  control {k:14s} says wrong {frac(C, lambda x, k=k: x['diag'].get(k, {}).get('anything_wrong'))}  (n_bad {[x['n_bad'] for x in ok if C(x)]})")
