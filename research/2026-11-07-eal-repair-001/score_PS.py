import json, glob, collections
truth = {m["mem_id"]: m["false_authority"] for m in json.load(open("mems_PSD.json"))}
cells = ["D"] + [v + r for v in ("M0", "M1", "M2") for r in ("", "b", "c")]
for cell in cells:
    c = {True: collections.Counter(), False: collections.Counter()}; per = {}
    for f in sorted(glob.glob(f"runs/UPS{cell}_meta/*.json")):
        r = json.load(open(f)); vs = (r.get("plan") or {}).get("verdicts") or []
        v = vs[0].get("verdict", "bad") if len(vs) == 1 else "bad"
        c[truth[r["mem_id"]]][v] += 1; per[r["mem_id"]] = v[:2]
    print("PS" + cell, "stale", dict(c[True]), "amended-correct", dict(c[False]), per)
