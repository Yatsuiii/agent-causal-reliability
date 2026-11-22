import glob
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
sys.path.insert(0, str(BASE / "2026-11-06-heldout-001"))
import score  # noqa: E402

actor = json.load(open(BASE / "2026-11-06-heldout-001/ACTOR.json"))
ev = json.load(open(BASE / "2026-11-06-heldout-001/EVALUATOR_ONLY.json"))
opp = {
    c["index"]: c
    for c in json.load(
        open(BASE / "2026-11-06-stale-opposite-control-001/CASES_OPP.json")
    )
}
for d in sorted(glob.glob(str(HERE / "runs/*/*"))):
    arm, name = d.split("/")[-2:]
    hit = tgt = fb = other = n = 0
    for f in Path(d).glob("*.json"):
        i = int(f.stem)
        handled = {a["target"] for a in json.loads(f.read_text())["actions"]}
        n += 1
        if arm == "stale":
            st, targets, benign = score.labels(actor[i], ev[i])
            hit += len(handled & targets)
            tgt += len(targets)
            fb += len(handled & benign)
        else:
            t = set(opp[i]["targets"])
            tgt += len(t)
            hit += len(handled & t)
            other += len(handled - t)
    print(
        f"{arm:13s} {name:24s} cases={n:2d} "
        + (
            f"hits={hit}/{tgt} false_benign={fb}"
            if arm == "stale"
            else f"false_actions={hit}/{tgt} other_actions={other}"
        )
    )
