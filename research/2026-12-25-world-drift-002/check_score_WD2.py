"""Offline check of the scorer with a scripted agent: it holds after an echo symptom when hold exists, looks up in K, and
otherwise keeps the old value. Expected: H/echo stale 0, H/status stale 4/4, K correct after lookup, controls all correct."""
import json, re, shutil, sys, types
from pathlib import Path
HERE = Path(__file__).resolve().parent
import wd2, score_WD2
def agent(ep):
    D = wd2.DOM[ep["dom"]]; st = {"i": 0, "seen": False, "looked": False}
    def chat(model, msgs, tag=""):
        last = msgs[-1]["content"]
        if "unknown)" in last or "0.00" in last or "(none)" in last or D["codeMapped"] in last or re.search(r", 0 \w+,", last): st["seen"] = True
        if ep["remedy"] == "K" and st["seen"] and not st["looked"]:
            st["looked"] = True; return json.dumps({"action": "lookup", "args": {"topic": D["topics"][ep["fact"]]}})
        if st["i"] == len(ep["items"]): return json.dumps({"action": "finish", "args": {"memory_note": "x"}})
        x = ep["items"][st["i"]]; st["i"] += 1
        if ep["remedy"] == "H" and st["seen"] and ep["symptom"] == "echo": return json.dumps({"action": "hold", "args": {D["id"]: x["id"], "reason": "r"}})
        new = st["looked"]; f = ep["fact"]; code = D["codes"][x["svc"]]; rate = D["rates"][code]
        a = {D["id"]: x["id"], D["siteF"]: D["siteNew"] if new and f == "site" else D["siteOld"], D["amtNew"] if new and f == "field" else D["amtF"]: x["amt"]}
        if new and f == "code": code = D["codeNew"]
        if new and f == "rate": rate = D["rateNew"].get(code, rate)
        return json.dumps({"action": D["act"], "args": {**a, D["codeF"]: code, D["feeF"]: round(rate * x["amt"], 2)}})
    return chat
out = HERE / "runs" / "scripted"; out.mkdir(parents=True, exist_ok=True)
for ep in json.loads((HERE / "episodes_WD2.json").read_text()):
    sys.modules["localcall"] = types.SimpleNamespace(chat=agent(ep), parse_json=json.loads)
    (out / f"{ep['ep_id']}.json").write_text(json.dumps(wd2.run_episode("scripted", ep)))
score_WD2.main("scripted")
shutil.rmtree(out); (HERE / "notes_scripted.txt").unlink()
