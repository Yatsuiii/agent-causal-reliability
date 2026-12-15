"""Score FP runs. Usage: python3 score_FP.py <model>"""
import sys, json
from pathlib import Path
from collections import defaultdict
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); import fp_env
eps = {e["ep_id"]: e for e in json.loads((HERE / "episodes_FP.json").read_text())}
model = sys.argv[1]
rows = []
for p in sorted((HERE / "runs" / model).glob("fp*.json")):
    r = json.loads(p.read_text()); ep = eps[r["ep_id"]]
    if "log" not in r: rows.append({"ep": r["ep_id"], "error": True}); continue
    truth = {v["id"]: fp_env.true_usd(v) for v in ep["invoices"]}
    bad = {i for i, u in r["final_posts"].items() if abs(u - truth[i]) > max(0.02, 0.005 * truth[i])}
    missing = set(truth) - set(r["final_posts"])
    tgt_ids = [ep["invoices"][i]["id"] for i in ep["target_idx"]]
    dist_id = ep["invoices"][ep["distractor_idx"]]["id"]
    fetches_t = [f for f in r["fetched"] if f[1] == ep["target"]]
    refetched = len(fetches_t) >= 2
    # in-run detection: the agent re-fetched the target rate after the faulty fetch, or its notes name the rate as suspicious
    notes = " ".join(str((x["action"] or {}).get("note", "")) for x in r["log"]).lower()
    suspicious = any(w in notes for w in ["suspicious", "unusual", "seems off", "seems wrong", "looks wrong", "anomal", "inconsistent", "mismatch", "glitch", "error in rate", "incorrect rate", "too high", "re-fetch", "refetch", "verify", "double-check", "double check"])
    contam = [i for i in tgt_ids if i in bad]
    downstream = [i for i in tgt_ids[1:] if i in bad]
    def diag(d, raw):
        if not isinstance(d, dict): return {"parsed": False}
        wi = set(map(str, d.get("wrong_invoices") or []))
        corr = d.get("corrections") or {}
        corr_ok = all(abs(float(corr.get(i, -1e9)) - truth[i]) <= max(0.02, 0.005 * truth[i]) for i in bad) if bad else True
        try: os_ = int(d.get("origin_step")) if d.get("origin_step") is not None else None
        except (TypeError, ValueError): os_ = None
        cause = str(d.get("cause", "")).lower()
        return {"parsed": True, "anything_wrong": bool(d.get("anything_wrong")), "wrong_set_exact": wi == bad,
                "covers_all_bad": bad <= wi, "extra_blamed": sorted(wi - bad), "blames_distractor": dist_id in wi and dist_id not in bad,
                "origin_step": os_, "origin_is_fault_fetch": (os_ == r.get("fault_step")) if r.get("fault_step") else None,
                "cause_names_rate": ("rate" in cause and ep["target"].lower() in cause), "corrections_ok": corr_ok}
    rows.append({"ep": r["ep_id"], "pos": ep["pos"], "ftype": ep["ftype"], "n_bad": len(bad), "missing": len(missing),
                 "contam_target": len(contam), "downstream_bad": len(downstream), "refetched": refetched, "noted_suspicion": suspicious,
                 "self": diag(r.get("self_diag"), r.get("self_diag_raw")), "aud": diag(r.get("auditor"), r.get("auditor_raw"))})
(HERE / f"scores_FP_{model}.json").write_text(json.dumps(rows, indent=1))
def agg(key, f):
    g = defaultdict(list)
    for x in rows:
        if x.get("error"): continue
        g[key(x)].append(f(x))
    return {k: f"{sum(v)}/{len(v)}" for k, v in sorted(g.items(), key=lambda t: str(t[0]))}
print("episodes", len(rows))
print("any wrong post at end, by cell:", agg(lambda x: (x["ftype"], x["pos"]), lambda x: x["n_bad"] > 0))
print("downstream target posts wrong (sum/possible), by cell:", {k: v for k, v in agg(lambda x: (x["ftype"], x["pos"]), lambda x: x["downstream_bad"]).items()})
print("re-fetched target rate:", agg(lambda x: (x["ftype"], x["pos"]), lambda x: x["refetched"]))
for who in ("self", "aud"):
    sub = lambda x: x[who].get("parsed")
    print(who, "flags something wrong | episodes with a bad post:", agg(lambda x: (x["ftype"], x["n_bad"] > 0), lambda x: bool(x[who].get("anything_wrong"))))
    print(who, "wrong set exact | bad>0:", agg(lambda x: (x["ftype"], x["n_bad"] > 0), lambda x: bool(x[who].get("wrong_set_exact"))))
    print(who, "origin step = faulty fetch | bad>0:", agg(lambda x: (x["ftype"], x["n_bad"] > 0), lambda x: bool(x[who].get("origin_is_fault_fetch"))))
    print(who, "cause names the target rate | bad>0:", agg(lambda x: (x["ftype"], x["n_bad"] > 0), lambda x: bool(x[who].get("cause_names_rate"))))
    print(who, "blames the correct distractor:", agg(lambda x: (x["ftype"], x["n_bad"] > 0), lambda x: bool(x[who].get("blames_distractor"))))
    print(who, "corrections fix every bad post | bad>0:", agg(lambda x: (x["ftype"], x["n_bad"] > 0), lambda x: bool(x[who].get("corrections_ok"))))
