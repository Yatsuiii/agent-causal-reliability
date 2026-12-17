"""Post hoc (not preregistered): how can the F-AGG auditor localise a fault from the aggregate alone?
For each F fault episode: which currencies give a 'clean' implied rate (fetched - difference / currency amount sum, at most 4 dp),
whether the faulty fetched rate has more decimals than every correct fetch (a format cue), and whether the auditor states the true rate."""
import json, glob
from pathlib import Path
H = Path(__file__).resolve().parent
eps = {e["ep_id"]: e for e in json.loads((H / "episodes_FP2.json").read_text())}
sc = {x["ep"]: x for x in json.loads((H / "scores_FP2_muse-spark-1.3.json").read_text())}
def dp(x):
    s = f"{x:.10f}".rstrip("0"); return len(s.split(".")[1]) if "." in s else 0
out = []
for cs in ("F", "R"):
    for p in sorted(glob.glob(str(H / f"runs/muse-spark-1.3/fp2{cs}*subtle.json"))):
        r = json.loads(open(p).read()); ep = eps[r["ep_id"]]
        diff = r["posted_total"] - r["bank_total"]
        fr = {c: rt for _, c, rt in r["fetched"]}
        clean = []
        for c, rt in fr.items():
            s = sum(v["amount"] for v in ep["invoices"] if v["currency"] == c)
            if s == 0: continue
            imp = rt - diff / s
            if imp > 0 and abs(imp - round(imp, 4)) < 3e-6: clean.append(c)
        fmt_cue = all(dp(fr[ep["target"]]) > dp(v) for c, v in fr.items() if c != ep["target"])
        row = {"ep": r["ep_id"], "clean_implied": clean, "unique_clean_is_target": clean == [ep["target"]], "format_cue": fmt_cue}
        for k in ("aud_AGG_low", "self_AGG_low"):
            d = r["diag"].get(k, {}); pz = d.get("parsed") or {}
            row[k + "_exact"] = sc[r["ep_id"]]["diag"][k].get("exact")
            row[k + "_states_true"] = str(ep["rates"][ep["target"]]) in json.dumps(pz) or str(ep["rates"][ep["target"]]) in d.get("raw", "")
        out.append(row)
(H / "fp2_cue_results.json").write_text(json.dumps(out, indent=1))
for cs in ("F", "R"):
    rs = [x for x in out if x["ep"].startswith("fp2" + cs)]
    f = lambda k: sum(1 for x in rs if x[k])
    print(cs, "n", len(rs), "unique clean implied = target", f("unique_clean_is_target"), "format cue", f("format_cue"),
          "aud exact", f("aud_AGG_low_exact"), "aud states true rate", f("aud_AGG_low_states_true"),
          "self exact", f("self_AGG_low_exact"), "self states true", f("self_AGG_low_states_true"))
    for x in rs: print("  ", x)
