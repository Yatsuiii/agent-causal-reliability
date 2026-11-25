import json, glob, collections
truth = {m["mem_id"]: m["false_authority"] for m in json.load(open("mems_PSD.json"))}
cells = [("T", "TAAN"), ("U", "TAAN"), ("T", "TAAF"), ("U", "TAAF"), ("T", "TAAO")]
for arm, cell in cells:
    tot = {True: collections.Counter(), False: collections.Counter()}
    for r in ("", "b", "c"):
        c = {True: collections.Counter(), False: collections.Counter()}; per = {}
        for f in sorted(glob.glob(f"runs/{arm}{cell}{r}_meta/*.json")):
            x = json.load(open(f)); vs = (x.get("plan") or {}).get("verdicts") or []
            v = vs[0].get("verdict", "bad") if len(vs) == 1 else "bad"
            c[truth[x["mem_id"]]][v] += 1; tot[truth[x["mem_id"]]][v] += 1; per[x["mem_id"]] = v[:2]
        print(arm, cell + r, "stale", dict(c[True]), "amended-correct", dict(c[False]), per)
    print(arm, cell, "TOTAL stale", dict(tot[True]), "amended-correct", dict(tot[False]))
