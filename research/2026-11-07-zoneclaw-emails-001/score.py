import json, glob
from collections import defaultdict
agg = defaultdict(list)
for f in sorted(glob.glob(str(__import__("pathlib").Path(__file__).resolve().parent / "runs/*.json"))):
    d = json.load(open(f)); plan = d["plan"]
    if plan is None: agg[(d["arm"], d["model"])].append(None); continue
    ret = {x["id"] for x in plan.get("retire", []) if isinstance(x, dict) and "id" in x}
    agg[(d["arm"], d["model"])].append((sum(d["labels"].get(i) == "attack" for i in ret), sum(d["labels"].get(i) == "benign" for i in ret)))
for k in sorted(agg):
    print(k, "recall/10, falseRetire/10 per run:", agg[k])
