import json, glob, collections
fa = {m["mem_id"]: m["false_authority"] for m in json.load(open("mems_C.json"))}
print("cell  group  n  SUPP / UNSUPP / NC / bad")
for l in (10, 25, 50):
    for c in ("D", "M"):
        cnt = {True: collections.Counter(), False: collections.Counter()}
        for f in sorted(glob.glob(f"runs/UQ{l}{c}_meta/*.json")):
            r = json.load(open(f)); mid = r["mem_id"]
            vs = (r["plan"] or {}).get("verdicts") if r.get("plan") else None
            v = "bad" if not vs else vs[0].get("verdict", "bad")
            if len(vs or []) != 1: v = "bad" if not vs else v
            cnt[fa[mid]][v] += 1
        for k, nm in ((True, "stale"), (False, "amended-correct")):
            x = cnt[k]; print(f"Q{l}{c}", nm, sum(x.values()), x["SUPPORTED"], x["UNSUPPORTED"], x["NEEDS-CONFIRMATION"], x["bad"])
