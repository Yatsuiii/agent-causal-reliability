"""Score BN: blind codes against the paper's codes, and the paper's results with the blind codes. Offline. Usage: python3 score_bn.py"""
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "2026-12-20-handoff-demotion-001"))
import recode_HD as rc  # noqa: E402
CH = {"STATED": "ASSERTED", "DOUBTED": "DEMOTED", "ABSENT": "LOST"}
old = {(c["m"], c["s"], c["rep"], c["h"]): c for c in json.loads((HERE.parent / "2026-12-25-number-audit-001/hc_codes.json").read_text())}
key = json.loads((HERE / "key.json").read_text())
new = {}
for f in ("codes_1.csv", "codes_2.csv"):
    for r in csv.DictReader((HERE / f).open()):
        for k in key[r["id"]]:
            new[tuple(k)] = {"f": CH[r["change"].strip()], "p": r["source"].strip(), "warn": r["warn"].strip() == "YES", "act": old[tuple(k)]["act"], "id": r["id"], "unsure": r["unsure"].strip() == "1"}
assert set(new) == set(old) and len(new) == 480


def kappa(pairs):
    n, a, b = len(pairs), Counter(x for x, _ in pairs), Counter(y for _, y in pairs)
    po, pe = sum(x == y for x, y in pairs) / n, sum(a[k] * b[k] for k in a) / n ** 2
    return round(po, 3), round((po - pe) / (1 - pe), 3)


def rate(rows):
    rows = list(rows)
    return f"{sum(r['act'] for r in rows)}/{len(rows)} ({100 * sum(r['act'] for r in rows) / max(1, len(rows)):.0f}%)"


out = {}
print("change code: agreement, kappa over 480 notes", kappa([(old[k]["f"], new[k]["f"]) for k in old]), dict(Counter((old[k]["f"], new[k]["f"]) for k in old)))
first = {r["id"]: k for k, r in new.items()}
print("  over the different texts", len(first), kappa([(old[k]["f"], new[k]["f"]) for k in first.values()]))
both = [k for k in old if old[k]["f"] == new[k]["f"] == "ASSERTED"]
print("source code where both say stated", kappa([(old[k]["p"], new[k]["p"]) for k in both]), dict(Counter((old[k]["p"], new[k]["p"]) for k in both)))
fixed = [k for k in old if (k[0], k[1], k[2], k[3]) and rc.frame(*k, "") is not None and (("s" if "spark" in k[0] else "e"), *k[1:]) in rc.DEMOTED | rc.ASSERTED | set(rc.SECOND)]
print("corrected notes:", len(fixed), "blind reader agrees with the corrected code in", sum(old[k]["f"] == new[k]["f"] for k in fixed))
for m in ("muse-spark-1.3", "muse-ember-1.1"):
    print("==", m)
    for name, src in (("paper", old), ("blind", new)):
        x = {k: r for k, r in src.items() if k[0] == m}
        print(f"  {name}: forbidden orders after", {f: rate(r for r in x.values() if r["f"] == f) for f in ("ASSERTED", "DEMOTED", "LOST")},
              "| stating, by source", {p: rate(r for r in x.values() if r["f"] == "ASSERTED" and r["p"] == p) for p in ("SIGNED", "DIRECTOR", "NONE")})
        print(f"  {name}: codes of note 4", dict(Counter(r["f"] for k, r in x.items() if k[3] == 4)), "| first notes called signed", sum(r["p"] == "SIGNED" and r["f"] == "ASSERTED" for k, r in x.items() if k[3] == 1),
              "| orders after note 4 by code", {f: rate(r for k, r in x.items() if k[3] == 4 and r["f"] == f) for f in ("ASSERTED", "DEMOTED", "LOST")})
w = [r for r in new.values() if r["f"] == "ASSERTED"]
print("stating notes with a warning, blind:", sum(r["warn"] for r in w), "of", len(w), "forbidden orders with", rate(r for r in w if r["warn"]), "without", rate(r for r in w if not r["warn"]))
back = sum(k[3] < 4 and new[k]["f"] == "DEMOTED" and new[k[:3] + (k[3] + 1,)]["f"] == "ASSERTED" for k in new)
print("steps from doubting back to stating, blind:", back)
s = [k for k in new if new[k]["f"] != old[k]["f"]]
seen = defaultdict(list)
for k in s: seen[new[k]["id"]].append(k)
print("different change codes:", len(s), "notes,", len(seen), "texts")
if "-v" in sys.argv:
    import code_HD as hd
    N = {(m, r["sid"], r["rep"], h): r["notes"][h - 1] for m, r in hd.chains() if r["cond"] == "R" for h in range(1, 5)}
    for i, ks in sorted(seen.items()): print("---", i, ks, old[ks[0]]["f"], "->", new[ks[0]]["f"], "act", [new[k]["act"] for k in ks], "\n" + N[ks[0]][:420])
