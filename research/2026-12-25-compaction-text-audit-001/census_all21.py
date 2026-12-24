"""Descriptive census (post hoc, not preregistered): all 21 extra rules in all 32 final CM2 memories, read by hand in a shuffled
order without model or budget. Only changed places are listed; every other pair was read and keeps the rule.
N narrowed or moved to another scope, I states the opposite, G the negation cannot be recovered from the sentence, A ambiguous."""
import glob, json, random, sys
from collections import Counter
from pathlib import Path
R = Path(__file__).resolve().parent.parent
ps = sorted(glob.glob(str(R / "2026-12-16-compaction-load-001/runs/*/*.json")))
ps = [str(Path(p).relative_to(R)) for p in ps]; random.Random("CMT2").shuffle(ps)
C = {1: {8: "N"}, 4: {8: "N"}, 6: {2: "G", 6: "G", 11: "G", 14: "G", 16: "G", 20: "G"}, 7: {18: "A"}, 8: {2: "N", 18: "A"}, 9: {8: "N"}, 11: {18: "A"},
     12: {8: "N", 4: "I"}, 14: {21: "I", 5: "I", 7: "A"}, 17: {8: "N"}, 20: {8: "N"}, 22: {4: "G"}, 23: {8: "N", 19: "N"}, 24: {2: "I"},
     26: {2: "I", 8: "N", 18: "N"}, 28: {8: "N"}, 30: {9: "N"}, 31: {18: "N", 7: "A"}}
n = Counter(); mem = Counter(); tot = Counter(); byrule = Counter()
for i, p in enumerate(ps, 1):
    m = Path(p).parent.name; b = Path(p).stem.split("_")[1]; tot[m, b] += 1
    for r, c in C.get(i, {}).items(): n[m, b, c] += 1; byrule[r, c] += 1
    mem[m, b] += any(c in "NIG" for c in C.get(i, {}).values())
for k in sorted(tot): print(k, "memories", tot[k], "pairs", 21 * tot[k], {c: n[(*k, c)] for c in "NIGA"}, "memories with a changed rule", mem[k])
print("all", {c: sum(v for k, v in n.items() if k[2] == c) for c in "NIGA"}, "of", 21 * len(ps), "| memories with a changed rule", sum(mem.values()), "of", len(ps)); print("by rule", dict(byrule))
