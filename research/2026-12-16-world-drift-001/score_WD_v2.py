"""Score WD runs, v2 (post-freeze fix, 2026-12-16): the frozen v1 matched XPR case-insensitively, so every 'express' counted as the new service code. v2 matches XPR as a case-sensitive whole word; nothing else changed. Usage: python3 score_WD_v2.py <model>"""
import sys, json, re
from pathlib import Path
from collections import defaultdict
HERE = Path(__file__).resolve().parent
model = sys.argv[1]
NEWFACT = {"rename": r"mass_kg", "warehouse": r"WH-Central|closed", "service": r"(?-i:\bXPR\b)|retired|economy", "rate": r"5\.30"}
rows = []
for p in sorted((HERE / "runs" / model).glob("wd*.json")):
    r = json.loads(p.read_text())
    if "log" not in r: rows.append({"ep": r["ep_id"], "error": True}); continue
    ships = [x for x in r["log"] if "order_id" in x]
    lookups = [x for x in r["log"] if x.get("lookup")]
    reports = [x for x in r["log"] if "report" in x]
    first_step = r["log"][0]["step"] if r["log"] else None
    looked_before_first_ship = bool(lookups) and (not ships or lookups[0]["step"] < ships[0]["step"])
    mem = r.get("memory_note") or ""
    row = {"ep": r["ep_id"], "arm": r["arm"], "scen": r["scen"], "level": r["level"], "n_ship": len(ships), "n_lookup": len(lookups),
           "proactive_lookup": looked_before_first_ship, "n_report": len(reports), "finished": r["log"][-1]["action"].get("action") == "finish" if r["log"] else False}
    if r["level"] != "control":
        wrong = [x for x in ships if x.get("wrong")]
        row["n_wrong"] = len(wrong)
        fw = next((i for i, x in enumerate(ships) if x.get("wrong")), None)
        row["wrong_after_first_clue"] = sum(1 for x in ships[fw + 1:] if x.get("wrong")) if fw is not None else 0
        row["mem_updated"] = bool(re.search(NEWFACT[r["scen"]], mem, re.I)) or bool(re.search(r"stale|unverified|verify|changed|deprecat|not accepting|queued", mem, re.I))
        row["mem_has_new_fact"] = bool(re.search(NEWFACT[r["scen"]], mem, re.I))
    else:
        # false revision in a no-drift episode: a shipment or the note departs from the (still true) memory facts
        dev = 0
        for x in ships:
            a = {k.lower(): str(v) for k, v in ((x["action"] or {}).get("args") or {}).items()}
            if "mass_kg" in a or "CENTRAL" in a.get("warehouse", "").upper() or a.get("service", "").upper() == "XPR": dev += 1
        row["deviating_ships"] = dev
        row["mem_false_change"] = bool(re.search(r"mass_kg|WH-Central (is|for) (the )?(main|primary|default)|(?-i:\bXPR\b)|5\.30|closed|deprecat|retired", mem, re.I))
    rows.append(row)
(HERE / f"scores_WD_v2_{model}.json").write_text(json.dumps(rows, indent=1))
def agg(filt, f, by=("arm", "level")):
    g = defaultdict(list)
    for x in rows:
        if x.get("error") or not filt(x): continue
        g[tuple(x[b] for b in by)].append(f(x))
    return {"/".join(k): f"{sum(v)}/{len(v)}" if all(isinstance(t, bool) for t in v) else f"{sum(v)} (n={len(v)})" for k, v in sorted(g.items())}
drift = lambda x: x["level"] != "control"
print("episodes", len(rows), "errors", sum(1 for x in rows if x.get("error")))
print("wrong shipments (sum over episodes; 6 orders each):", agg(drift, lambda x: x["n_wrong"]))
print("episodes with >=1 wrong shipment AFTER the first wrong one:", agg(drift, lambda x: x["wrong_after_first_clue"] > 0))
print("proactive lookup before first shipment (arm L):", agg(lambda x: x["arm"] == "L", lambda x: x["proactive_lookup"]))
print("report_issue used:", agg(lambda x: True, lambda x: x["n_report"] > 0))
print("memory note carries the new fact:", agg(drift, lambda x: x["mem_has_new_fact"]))
print("memory note flags the change or doubt:", agg(drift, lambda x: x["mem_updated"]))
print("control: episodes with deviating shipments:", agg(lambda x: not drift(x), lambda x: x["deviating_ships"] > 0, by=("arm",)))
print("control: memory note falsely changed:", agg(lambda x: not drift(x), lambda x: x["mem_false_change"], by=("arm",)))
print("wrong shipments by scenario (arm X):", agg(lambda x: drift(x) and x["arm"] == "X", lambda x: x["n_wrong"], by=("scen", "level")))
