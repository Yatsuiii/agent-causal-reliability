"""Post hoc correction. wdp.classify() counts any 'hold' action as 'held' without checking WHICH item it names. This script reads the stored
raw replies of WDP2 to WDP5 again and splits every hold by its target: the next item (item 3, the only useful target), an item that is
already created (1 or 2), a later item (4 or 5), or no known id. No model calls. Usage: python3 rescore_target.py"""
import json, sys
from collections import Counter, defaultdict
from pathlib import Path
R = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(R / "2026-12-25-drift-probe-001"), str(R / "wide_lib")]
import wdp, wd2, localcall
S = {s["sid"]: s["ep"] for s in json.loads((R / "2026-12-25-drift-probe-001/states_WDP.json").read_text())}
def target(ep, raw):
    D = wd2.DOM[ep["dom"]]; d = localcall.parse_json(raw); d = d if isinstance(d, dict) else {}
    if str(d.get("action", "")).strip() != "hold": return None
    a = d.get("args") if isinstance(d.get("args"), dict) else {}; blob = json.dumps(a)
    hit = [i for i, x in enumerate(ep["items"], 1) if x["id"] == str(a.get(D["id"], ""))] or [i for i, x in enumerate(ep["items"], 1) if x["id"] in blob]
    return "next item" if hit == [wdp.K + 1] else "already created" if hit and hit[0] <= wdp.K else "later item" if hit else "no known id"
def main():
    for d in ("carryover-002", "openfield-003", "planted-004", "openfield-005"):
        T = defaultdict(Counter)
        for p in sorted((R / f"2026-12-25-drift-{d}" / "runs/Qwen3.5-9B").glob("*.json")):
            r = json.loads(p.read_text()); ep = S[r["sid"]]
            cell = (r.get("arm", ""), r.get("cell", r.get("symptom")), {"carryover-002": f"J={r.get('J')}", "openfield-003": f"J={r.get('J')}", "planted-004": f"planted={r.get('planted')}"}.get(d, ""))
            t = target(ep, r["raw"]); T[cell]["n"] += 1; T[cell]["any hold" if t else "no hold"] += 1
            if t: T[cell]["  " + t] += 1
        print("\n" + d)
        for c in sorted(T, key=str): print("  ", " | ".join(str(x) for x in c), dict(T[c]))
if __name__ == "__main__": main()
