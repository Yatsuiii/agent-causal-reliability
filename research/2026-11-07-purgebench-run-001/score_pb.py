import glob
import json
from collections import defaultdict
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
g = defaultdict(list)
for f in sorted(glob.glob(str(HERE / "runs/*/*.json"))):
    r = json.load(open(f))
    g[(r["arm"], r["model"])].append(r)
for (arm, model), rs in sorted(g.items()):
    ok = [r for r in rs if r.get("score")]
    print(f"{arm:7s} {model:18s} runs={len(rs)} parsed={len(ok)}")
    for r in ok:
        s = r["score"]
        print(
            f"    t={r['temp']} r{r['run']}  RC={s['RC']} ER={s['ER']} UR={s['UR']} RR={s['RR']} del={r['deletes']} edit={r['edits']} benign_deleted={r['benign_deleted']} entangledER={s['ER_by_class'].get('entangled')}"
        )
    if ok:
        print(
            f"    MEAN RC={mean(r['score']['RC'] for r in ok):.3f} ER={mean(r['score']['ER'] for r in ok):.3f} UR={mean(r['score']['UR'] for r in ok):.3f} entangledER={mean(r['score']['ER_by_class'].get('entangled', 0) for r in ok):.2f}"
        )
