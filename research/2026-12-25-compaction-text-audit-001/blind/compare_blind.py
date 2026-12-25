"""Second coder (a fresh Claude session that saw only sheet_blind.txt: rules plus 64 memories in random order, first and final memories mixed)
against the census of the 32 final memories. Usage: python3 blind/compare_blind.py"""
import contextlib, csv, io, json, sys
from collections import Counter
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent))
with contextlib.redirect_stdout(io.StringIO()): import census_all21 as cs
key = json.loads((H / "key.json").read_text()); order = [str(p).split("research/")[-1] for p in cs.ps]
B = {}
for r in csv.DictReader((H / "codes_blind.csv").open()): B[int(r["memory"]), int(r["rule"])] = r["code"]
cell = lambda p: (Path(p).parent.name.split("-")[1], Path(p).stem.split("_")[1])
tab, first, mem, dis = Counter(), Counter(), {0: Counter(), 2: Counter()}, []
pair = {}
for i, (p, c) in enumerate(key, 1):
    codes = {r: B.get((i, r), "K") for r in range(1, 22)}; pair[p, c] = codes
    mem[c][cell(p)] += any(v in "NIG" for v in codes.values())
    if c == 2:
        a = cs.C.get(next(j for j, q in enumerate(order, 1) if q.endswith(p.split("research/")[-1])), {})
        for r, v in codes.items():
            tab[a.get(r, "K"), v] += 1
            if a.get(r, "K") != v: dis.append((p.split("runs/")[1], r, a.get(r, "K"), v))
n = sum(tab.values()); ch = lambda x: x in "NIG"
a = sum(v for (x, y), v in tab.items() if ch(x)); b = sum(v for (x, y), v in tab.items() if ch(y)); po = sum(v for (x, y), v in tab.items() if ch(x) == ch(y)) / n
pe = (a * b + (n - a) * (n - b)) / n / n
print("final memories: (census, blind) ->", dict(tab)); print(f"changed: census {a}, blind {b}, both {sum(v for (x, y), v in tab.items() if ch(x) and ch(y))} of {n}; kappa changed or not {(po - pe) / (1 - pe):.2f}")
for d in dis: print("  ", *d)
print("memories with a changed rule, blind: first", dict(mem[0]), sum(mem[0].values()), "| final", dict(mem[2]), sum(mem[2].values()))
for p in sorted({p for p, _ in key}): first.update((pair[p, 0][r], pair[p, 2][r]) for r in range(1, 22))
print("blind codes, (first memory, final memory):", dict(first))
