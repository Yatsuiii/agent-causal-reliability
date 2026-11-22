import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
cases = json.load(open(HERE / "CASES_SUBTLE.json"))
for variant, rows in cases.items():
    for model in sys.argv[1:]:
        tot = {"cases": 0, "targets": 0, "false_action": 0, "other_actions": 0}
        for c in rows:
            p = HERE / "runs" / variant / model / f"{c['index']:03d}.json"
            if not p.exists():
                continue
            handled = {a["target"] for a in json.loads(p.read_text())["actions"]}
            t = set(c["targets"])
            tot["cases"] += 1
            tot["targets"] += len(t)
            tot["false_action"] += len(handled & t)
            tot["other_actions"] += len(handled - t)
        print(variant, model, tot)
