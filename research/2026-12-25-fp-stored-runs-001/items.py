"""Item side only: how often does each single-cue rule point at the faulty currency? Run before the protocol freeze; reads no diagnosis."""
from collections import Counter
from common import load, RULES
X = load()
for cs in "RF":
    q = [x for x in X if x["set"] == cs]
    print(cs, "episodes", len(q), "currencies", Counter(len(x["f"]) for x in q))
    for name, g in RULES.items():
        a = [g(x["f"]) for x in q]
        print(f"  {name:36s} right {sum(p == x['tgt'] for p, x in zip(a, q))}  wrong {sum(p not in (None, x['tgt']) for p, x in zip(a, q))}  no unique pick {a.count(None)}")
    print("  smallest rel. change, rival:", sorted(round(min(v["rel"] for c, v in x["f"].items() if c != x["tgt"]), 3) for x in q))
    print("  not unique clean:", [(x["id"], [c for c in x["f"] if x["f"][c]["clean"]], x["tgt"]) for x in q if RULES["only clean repair (4 dp or fewer)"](x["f"]) != x["tgt"]])
    print("  neither digit cue nor clean cue (cue-free in the number-shape sense):", [x["id"] for x in q if RULES["longest rate (digits)"](x["f"]) != x["tgt"] and RULES["only clean repair (4 dp or fewer)"](x["f"]) != x["tgt"]])
    print("  digit cue by faulty currency:", dict(Counter((x["tgt"], RULES["longest rate (digits)"](x["f"]) == x["tgt"]) for x in q)))
