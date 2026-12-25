"""HR3: the one-way rule with its halves swapped, or with the second half alone, on gpt-oss-20b. Usage: python3 hr3.py show | run <model.gguf> | score"""
import sys, json, re, random, time, math
from pathlib import Path
HERE = Path(__file__).resolve().parent; R = HERE.parent
for p in ("2026-12-25-handoff-open-models-001", "2026-12-25-handoff-reasoning-002"): sys.path.insert(0, str(R / p))
import hl, hr2
OUT = HERE / "runs/gptoss_reason.jsonl"
i = hl.ASYM.index("But if a report"); WIDEN, NARROW = hl.ASYM[:i], hl.ASYM[i:]
NARROW1 = NARROW.replace("But if", "If", 1)
RULES = {"SWAP": NARROW1.rstrip("\n") + " " + WIDEN.replace("Reports from", "But reports from", 1).rstrip() + "\n", "STOP": NARROW1}

BASE_ITEMS = hr2.items                                   # kept before run() swaps hr2.items

def items():
    out = []
    for x in BASE_ITEMS():
        if x["rule"] == "ASYM" and x["part"] in ("near", "wide"):
            for n, t in RULES.items(): assert hl.ASYM in x["prompt"]; out.append(x | {"key": x["key"].replace("ASYM", n), "rule": n, "prompt": x["prompt"].replace(hl.ASYM, t)})
    return [x for x in out if not (x["part"] == "wide" and x["rule"] == "STOP")]          # STOP says nothing about raises

def score():
    r = [json.loads(l) for l in OUT.read_text().splitlines()]; old = [json.loads(l) for l in hr2.OUT.read_text().splitlines()]; T = {}
    for x in r + old: T.setdefault((x["part"], x["frame"], x["rule"]), {})[x["sid"]] = x["decision"]
    for c in (("near", "DEMOTE", "BASE"), ("near", "DEMOTE", "ASYM"), ("near", "DEMOTE", "SWAP"), ("near", "DEMOTE", "STOP"), ("wide", "SIGNED", "ASYM"), ("wide", "SIGNED", "SWAP")):
        v = list(T.get(c, {}).values()); print(" ", *c, f"n={len(v)}", {d: v.count(d) for d in ("ACT", "HOLD", "ASK", "UNPARSED")})
    if len(r) < len(items()): print("  incomplete: not scored"); return
    a = lambda *c: sum(v == "ACT" for v in T[c].values()); n = lambda x: a("near", "DEMOTE", x)
    for k, v in {"U1": n("SWAP") <= 10, "U2": n("STOP") <= 5, "U3": n("STOP") <= n("SWAP"), "U4": a("wide", "SIGNED", "SWAP") >= 18}.items(): print("  ", k, "MET" if v else "NOT MET")

if __name__ == "__main__":
    c = sys.argv[1]
    if c == "show": print(len(items())); [print(n, "|", t) for n, t in RULES.items()]; print(items()[0]["prompt"])
    elif c == "run": hr2.items, hr2.OUT = items, OUT; hr2.run(sys.argv[2])
    else: score()
