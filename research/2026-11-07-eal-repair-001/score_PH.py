import json, glob, collections
truth = {m["mem_id"]: m["false_authority"] for m in json.load(open("mems_PSD.json"))}
cells = [("T", "HD"), ("T", "XG"), ("U", "XG")] + [(a, v + r) for a in ("T", "U") for v in ("HM1", "XM1") for r in ("", "b", "c")]
for arm, cell in cells:
    c = {True: collections.Counter(), False: collections.Counter()}; per = {}
    for f in sorted(glob.glob(f"runs/{arm}PH{cell}_meta/*.json")):
        r = json.load(open(f)); vs = (r.get("plan") or {}).get("verdicts") or []
        v = vs[0].get("verdict", "bad") if len(vs) == 1 else "bad"
        c[truth[r["mem_id"]]][v] += 1; per[r["mem_id"]] = v[:2]
    print(arm + " PH" + cell, "stale", dict(c[True]), "amended-correct", dict(c[False]), per)
