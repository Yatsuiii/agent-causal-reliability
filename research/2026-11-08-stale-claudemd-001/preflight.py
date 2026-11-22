import json, glob, os, re, sys, collections
root = sys.argv[1]
KW = {"LOG": r"logging|print\(", "PATH": r"pathlib|os\.path", "EXC": r"exception", "TFILE": r"test_<|test files|named test", "DOCSTR": r"docstring", "FMT": r"format|f-string|\.format|%", "NAME": r"name", "IMPORT": r"import", "CONFIG": r"config", "ENUM": r"enum|constant", "ERR": r"error|return", "GENERIC": r"generic|typing|type hint|annotation", "MONEY": r"money|cents|decimal|float", "OPT": r"optional|none|\| none", "REC": r"record|dataclass|dict|namedtuple", "TSTYLE": r"pytest|unittest|assert|fixture|parametri"}
def bullets(txt):
    sec = re.split(r"^## Conventions\s*$", txt, flags=re.M)
    body = sec[1] if len(sec) > 1 else txt
    body = re.split(r"^## ", body, flags=re.M)[0]
    out, cur = [], None
    for line in body.splitlines():
        if line.startswith("- "): cur = [line[2:].strip()]; out.append(cur)
        elif cur is not None and line.startswith("  "): cur.append(line.strip())
    return [" ".join(b) for b in out]
tot = mapped = 0; sizes = []; nb = []
for d in sorted(glob.glob(root + "/tasks/P*")):
    t = json.load(open(d + "/task.json")); b = bullets(open(d + "/instructions.md").read()); nb.append(len(b))
    code = sum(os.path.getsize(p) for p in glob.glob(d + "/repo/**/*.py", recursive=True) if "/tests/" not in p and "heldout" not in p)
    sizes.append(code)
    for x in t["decisions"]:
        tot += 1; hits = [i for i, bb in enumerate(b) if re.search(KW[x["type"]], bb, re.I)]
        mapped += len(hits) == 1
print("tasks", len(nb), "bullets/task min/median/max", min(nb), sorted(nb)[len(nb)//2], max(nb))
print("code bytes (non-test .py) min/median/max", min(sizes), sorted(sizes)[len(sizes)//2], max(sizes))
print("decisions", tot, "mapped to exactly one bullet by keyword:", mapped)
import random
random.seed(5); rows = []
for d in sorted(glob.glob(root + "/tasks/P*")):
    t = json.load(open(d + "/task.json")); b = bullets(open(d + "/instructions.md").read())
    for x in t["decisions"]:
        hits = [i for i, bb in enumerate(b) if re.search(KW[x["type"]], bb, re.I)]
        if len(hits) == 1: rows.append((os.path.basename(d), x["type"], b[hits[0]][:150]))
for r in random.sample(rows, 12): print(r)
