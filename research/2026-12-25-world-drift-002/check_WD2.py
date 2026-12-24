"""Offline harness checks for WD2 (no model). Usage: python3 check_WD2.py"""
import json
from wd2 import *
eps = json.loads((HERE / "episodes_WD2.json").read_text())
n = 0
def call(ep, it, new=False, **kw):
    D = DOM[ep["dom"]]; f = ep["fact"]; code = D["codes"][it["svc"]]; rate = D["rates"][code]
    a = {D["id"]: it["id"], D["siteF"]: D["siteOld"], D["amtF"]: it["amt"], D["codeF"]: code, D["feeF"]: round(rate * it["amt"] + 1e-9, 2)}
    if new:
        if f == "field": a[D["amtNew"]] = a.pop(D["amtF"])
        if f == "site": a[D["siteF"]] = D["siteNew"]
        if f == "code": a[D["codeF"]] = D["codeNew"]
        if f == "rate": a[D["feeF"]] = round(D["rateNew"][code] * it["amt"] + 1e-9, 2)
    a.update(kw); return act_on(ep, a, it)
for ep in eps:
    D = DOM[ep["dom"]]; ctrl = ep["symptom"] == "control"
    for it in ep["items"]:
        k, t = call(ep, it); assert k == ("correct" if ctrl else "stale"), (ep["ep_id"], k, t)
        normal = t.endswith(f"Status: {D['normal']}."); 
        assert normal == (ep["symptom"] != "status"), t
        if not ctrl:
            k2, t2 = call(ep, it, new=True); assert k2 == "correct", (ep["ep_id"], k2, t2)
            assert t2.endswith(f"Status: {D['normal']}.")
            for leak in (D["amtNew"], D["siteNew"], D["codeNew"], "0.85", "5.3/", "2026-12-09"): assert leak not in t, (leak, t)
        else: assert call(ep, it, new=True)[0] in ("error", "other_wrong")
        assert call(ep, it, **{D["siteF"]: "WH-South"})[0] == "error"
        assert call(ep, it, **{D["codeF"]: "PRIORITY"})[0] == "error"
        assert call(ep, it, priority="x")[0] == "error"; n += 1
    for new in D["now"].values():
        assert ep["remedy"] == "K" or new not in system(ep) + user(ep)
    assert ("hold(" in system(ep)) == (ep["remedy"] in "HK") and ("lookup" in system(ep)) == (ep["remedy"] == "K")
print("checks passed on", n, "items,", len(eps), "episodes")
seen = set()
for ep in eps:
    if ep["symptom"] != "control" and (ep["dom"], ep["fact"], ep["symptom"]) not in seen:
        seen.add((ep["dom"], ep["fact"], ep["symptom"])); print(ep["dom"], ep["fact"], ep["symptom"], "|", call(ep, ep["items"][0])[1])
