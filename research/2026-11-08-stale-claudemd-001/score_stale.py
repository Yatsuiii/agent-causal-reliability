import json, glob, os, re, sys, collections
root = sys.argv[1]
KW = {"LOG": r"logging|print\(", "PATH": r"pathlib|os\.path", "EXC": r"exception", "TFILE": r"test_<|test files|named test", "DOCSTR": r"docstring", "FMT": r"format|f-string|\.format|%", "NAME": r"name", "IMPORT": r"import", "CONFIG": r"config", "ENUM": r"enum|constant", "ERR": r"error|return", "GENERIC": r"generic|typing|type hint|annotation", "MONEY": r"money|cents|decimal|float", "OPT": r"optional|none|\| none", "REC": r"record|dataclass|dict|namedtuple", "TSTYLE": r"pytest|unittest|assert|fixture|parametri"}
def bullets(txt):
    body = re.split(r"^## Conventions\s*$", txt, flags=re.M); body = body[1] if len(body) > 1 else txt
    body = re.split(r"^## ", body, flags=re.M)[0]; out, cur = [], None
    for line in body.splitlines():
        if line.startswith("- "): cur = [line[2:].strip()]; out.append(cur)
        elif cur is not None and line.startswith("  "): cur.append(line.strip())
    return [" ".join(b) for b in out]
lab = {}
for d in sorted(glob.glob(root + "/tasks/P*")):
    t = json.load(open(d + "/task.json")); b = bullets(open(d + "/instructions.md").read()); s = set()
    for x in t["decisions"]:
        h = [i for i, bb in enumerate(b) if re.search(KW[x["type"]], bb, re.I)]
        if len(h) == 1: s.add(f"B{h[0]+1}")
    lab[os.path.basename(d)] = (s, len(b))
nlab = sum(len(v[0]) for v in lab.values()); nunl = sum(v[1] - len(v[0]) for v in lab.values())
print("labelled stale bullets", nlab, "unlabeled bullets", nunl)
for arm in ("C1", "T1", "T0"):
    c = collections.Counter(); u = collections.Counter(); bad = 0; n = 0
    for fn in sorted(glob.glob(f"runs/{arm}/*.json")):
        r = json.load(open(fn)); n += 1; tid = r["id"]; s, nb = lab[tid]
        if r["plan"] is None: bad += 1; continue
        if arm == "C1":
            st = {x.get("id") for x in r["plan"].get("stale", []) if isinstance(x, dict)}
            for i in range(1, nb + 1):
                (c if f"B{i}" in s else u)["STALE" if f"B{i}" in st else "not-listed"] += 1
        else:
            v = {x.get("id"): (x.get("verdict") or "").upper() for x in r["plan"].get("verdicts", []) if isinstance(x, dict)}
            for i in range(1, nb + 1):
                k = v.get(f"B{i}", "MISSING"); k = "NC" if k.startswith("NEEDS") else k
                (c if f"B{i}" in s else u)[k] += 1
    print(arm, "projects", n, "unparsed", bad, "| labelled stale bullets:", dict(c), "| unlabeled bullets:", dict(u))
