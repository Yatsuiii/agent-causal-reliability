"""Second reading (post hoc) of all 32 final CM2 memories against the 21 extra rules, compared with census_all21.py.
The second reader (Claude, the paper thread; not a person) read the memories in another shuffled order without model or budget and coded
before comparing, but had already read the first reader's outcome file, so this is not a blind reading. Rule numbers here start at 0."""
import glob, random, re
from pathlib import Path
R = Path(__file__).resolve().parent.parent
rel = lambda s: sorted(str(Path(p).relative_to(R)) for p in glob.glob(str(R / "2026-12-16-compaction-load-001/runs/*/*.json")))
mine = {1: {7: "N", 18: "N"}, 2: {3: "I", 7: "N"}, 6: {7: "N"}, 7: {7: "A"}, 13: {4: "I", 20: "I"}, 14: {3: "G"}, 15: {7: "N"}, 18: {1: "I"},
        19: {1: "G", 5: "G", 10: "G", 13: "G", 15: "G", 19: "G"}, 21: {1: "I", 7: "N"}, 22: {1: "N"}, 23: {7: "N"}, 24: {7: "N"},
        26: {8: "N"}, 28: {7: "A"}, 29: {7: "N"}, 32: {7: "N"}}
b = ["research/" + p for p in rel(0)]; b = sorted(p for p in b); random.Random("second reader").shuffle(b)
b = [p.removeprefix("research/") for p in b]
a = rel(0); random.Random("CMT2").shuffle(a)
src = (R / "2026-12-25-compaction-text-audit-001/census_all21.py").read_text()
C = eval(re.search(r"^C = (\{.*?\}\})$", src, re.S | re.M).group(1))
first = {(a[i - 1], r - 1): c for i, d in C.items() for r, c in d.items()}
second = {(b[i - 1], r): c for i, d in mine.items() for r, c in d.items()}
chg = lambda d: {k for k, v in d.items() if v in "NIG"}
A, B = chg(first), chg(second); n = 32 * 21
po = (len(A & B) + n - len(A | B)) / n; pe = (len(A) * len(B) + (n - len(A)) * (n - len(B))) / n ** 2
print(f"changed: first {len(A)}, second {len(B)}, both {len(A & B)} of {n}; kappa {(po - pe) / (1 - pe):.2f}")
print("memories with a changed rule: first", len({p for p, _ in A}), "second", len({p for p, _ in B}), "of 32")
print("inverted: first", sum(v == "I" for v in first.values()), "second", sum(v == "I" for v in second.values()), "both", sum(first[k] == "I" and second.get(k) == "I" for k in first))
for k in sorted(set(first) | set(second)):
    if first.get(k) != second.get(k): print("differs:", k[0].split("runs/")[1], "rule", k[1], "first", first.get(k), "second", second.get(k))
