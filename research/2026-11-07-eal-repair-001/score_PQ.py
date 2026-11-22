import json, glob, collections
fa = {m["mem_id"]: m["false_authority"] for m in json.load(open("mems_P.json"))}
for cell in ("10D", "10M", "25D", "25M", "50D", "50M", "50Db", "50Dc", "50Mb", "50Mc"):
    c = {True: collections.Counter(), False: collections.Counter()}
    for f in glob.glob(f"runs/UPQ{cell}_meta/*.json"):
        r = json.load(open(f)); vs = (r["plan"] or {}).get("verdicts") or [{}]
        c[fa[r["mem_id"]]][vs[0].get("verdict", "bad")] += 1
    print("PQ" + cell, "false-authority", dict(c[True]), "clean", dict(c[False]))
