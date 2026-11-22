import json, glob, collections, sys
root = sys.argv[1]
c = collections.Counter(); n = 0
for f in sorted(glob.glob(root + "/tasks/P*/task.json")):
    d = json.load(open(f)); n += 1
    for x in d["decisions"]: c[(x["type"], x["doc_side"])] += 1
print(n, "tasks; decisions by (type, doc_side):", sorted(c.items()))
