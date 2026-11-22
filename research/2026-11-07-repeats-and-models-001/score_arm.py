"""Score every completed run. Stale: hit/false_benign per run; controls: false actions per run."""

import glob
import json
import sys
from collections import defaultdict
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
sub = {
    v: {c["index"]: c for c in rows}
    for v, rows in json.load(
        open(BASE / "2026-11-06-stale-subtle-control-001/CASES_SUBTLE.json")
    ).items()
}
res = defaultdict(list)
for d in sorted(glob.glob(str(HERE / "runs/*/*"))):
    arm, name = d.split("/")[-2:]
    files = sorted(Path(d).glob("*.json"))
    if not files:
        continue
    hit = tgt = fb = other = n = 0
    for f in files:
        i = int(f.stem)
        row = json.loads(f.read_text())
        handled = {a["target"] for a in row["actions"]}
        n += 1
        if arm == "stale":
            st, targets, benign = score.labels(actor[i], ev[i])
            hit += len(handled & targets)
            tgt += len(targets)
            fb += len(handled & benign)
        else:
            cases = opp if arm == "opp_explicit" else sub[arm.split("_", 1)[1]]
            t = set(cases[i]["targets"])
            tgt += len(t)
            hit += len(handled & t)
            other += len(handled - t)
    res[(arm, name.rsplit("_r", 1)[0])].append((name, n, hit, tgt, fb, other))
for (arm, cfg), runs in sorted(res.items()):
    for name, n, hit, tgt, fb, other in runs:
        label = "hits" if arm == "stale" else "false_actions"
        extra = f" false_benign={fb}" if arm == "stale" else f" other_actions={other}"
        print(f"{arm:14s} {name:34s} cases={n:2d} {label}={hit}/{tgt}{extra}")
