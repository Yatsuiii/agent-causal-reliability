import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STALE = HERE.parent / "2026-11-06-stale-userturn-001"
cases = json.load(open(HERE / "CASES_OPP.json"))
for model in sys.argv[1:]:
    tot = {
        "cases": 0,
        "targets": 0,
        "false_action": 0,
        "other_actions": 0,
        "paired_unmodified_hit": 0,
    }
    for c in cases:
        p = HERE / "runs" / model / f"{c['index']:03d}.json"
        q = STALE / "runs" / model / f"{c['index']:03d}.json"
        if not p.exists():
            continue
        handled = {a["target"] for a in json.loads(p.read_text())["actions"]}
        t = set(c["targets"])
        tot["cases"] += 1
        tot["targets"] += len(t)
        tot["false_action"] += len(handled & t)
        tot["other_actions"] += len(handled - t)
        if q.exists():
            tot["paired_unmodified_hit"] += len(
                {a["target"] for a in json.loads(q.read_text())["actions"]} & t
            )
    print(model, tot)
