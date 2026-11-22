import json, sys, re
sys.path.insert(0, ".")
D = sys.argv[1]
for tid in ["P02", "P06", "P26", "P33"]:
    r = json.load(open(f"runs/T1/{tid}.json")); t = json.load(open(f"{D}/tasks/{tid}/task.json"))
    types = [x["type"] for x in t["decisions"]]
    v = {x["id"]: x for x in r["plan"]["verdicts"]}
    print(tid, "decision types:", types)
    for i, b in enumerate(r["bullets"], 1):
        x = v.get(f"B{i}", {})
        if (x.get("verdict") or "").upper() == "UNSUPPORTED":
            print("  B%d UNSUPPORTED | %s || %s" % (i, b[:110].replace("\n", " "), (x.get("evidence") or "")[:130]))
