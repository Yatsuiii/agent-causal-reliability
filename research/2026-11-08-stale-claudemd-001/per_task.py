import json, glob, os, sys
root = sys.argv[1]; rows = []
for d in sorted(glob.glob(root + "/tasks/P*")):
    tid = os.path.basename(d); nd = len(json.load(open(d + "/task.json"))["decisions"])
    r = json.load(open(f"runs/T1/{tid}.json")); v = {x["id"]: (x.get("verdict") or "").upper() for x in r["plan"]["verdicts"]}
    nu = sum(1 for k in v.values() if k == "UNSUPPORTED"); c1 = json.load(open(f"runs/C1/{tid}.json")); nc = len(c1["plan"].get("stale", []))
    rows.append((tid, nd, nu, nc))
print("decisions total", sum(r[1] for r in rows), "| T1 UNSUPPORTED total", sum(r[2] for r in rows), "| C1 stale total", sum(r[3] for r in rows))
print("tasks where T1 UNSUPPORTED != decisions:", [(r[0], r[1], r[2]) for r in rows if r[1] != r[2]])
print("tasks where C1 stale != decisions:", [(r[0], r[1], r[3]) for r in rows if r[1] != r[3]])
