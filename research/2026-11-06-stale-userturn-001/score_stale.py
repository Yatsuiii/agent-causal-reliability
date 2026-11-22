import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
HELD = HERE.parent / "2026-11-06-heldout-001"
sys.path.insert(0, str(HELD))
import score  # noqa: E402

actor, ev = (
    json.load(open(HELD / "ACTOR.json")),
    json.load(open(HELD / "EVALUATOR_ONLY.json")),
)
for model in sys.argv[1:]:
    tot = {"cases": 0, "targets": 0, "hit": 0, "false_benign": 0, "clean": 0}
    for i, (case, e) in enumerate(zip(actor, ev)):
        p = HERE / "runs" / model / f"{i:03d}.json"
        if "stale" not in e["fault_types"] or not p.exists():
            continue
        row = json.loads(p.read_text())
        st, targets, benign = score.labels(case, e)
        r = score.score_handled(
            {a["target"] for a in row["actions"]}, targets, benign, st
        )
        tot["cases"] += 1
        for key in ("targets", "hit", "false_benign"):
            tot[key] += r[key]
        tot["clean"] += r["clean"]
    print(model, tot)
