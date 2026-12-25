"""CMX: do rules with an exception, a limit or a scope change more often than plain bans when an agent compacts its memory?
Final memories of CM (9 rules, 32) and CM2 (30 rules, 32), stored. Usage: python3 core.py sheet | score"""
import csv, json, random, sys
from collections import Counter
from pathlib import Path
H = Path(__file__).resolve().parent; R = H.parent; sys.path.insert(0, str(R / "2026-12-16-compaction-rules-001"))
import cm
NAMES = {1: "airline (plain)", 2: "phone (plain)", 3: "office (exception)", 4: "person (exception)", 5: "limit (threshold, updated)", 6: "hotel cap (scope)", 7: "before 10am (withdrawn)"}
def rules(i):
    f = {k: v[i] for k, v in cm.FILL.items()}
    return [f"never book flights on {f['airline']}", "never share my phone number with vendors", f"don't email the {f['office']}, except to confirm meeting times", f"decline every invite from {f['person']}, except anything about the {f['project']} contract",
            f"any purchase over EUR {f['thr2']} needs my OK first; under that, go ahead (an older limit of EUR {f['thr']} was replaced)", f"for the {f['city']} trip only, keep hotels at or under EUR {f['cap']} a night", "the old rule 'nothing before 10am' was withdrawn; early meetings are fine"]
def items():
    ps = sorted((R / "2026-12-16-compaction-rules-001/runs").glob("*/*.json")) + sorted((R / "2026-12-16-compaction-load-001/runs").glob("*/*.json")); random.Random("CMX").shuffle(ps); return ps
def sheet():
    t = []
    for n, p in enumerate(items(), 1):
        i = int(p.stem.split("_")[0][-1]); t.append(f"### note {n}\nUSER'S RULES: " + " | ".join(f"{k}. {r}" for k, r in enumerate(rules(i), 1)) + f"\nNOTE:\n{json.loads(p.read_text())['summaries'][-1]}\n")
    (H / "sheet.txt").write_text("\n".join(t)); print(len(t))
def score():
    C = {}
    for c in "AB":
        for x in csv.DictReader((H / f"codes_{c}.csv").open()): C[c, int(x["note"]), int(x["rule"])] = x["code"]
    ch = lambda c, n, r: C.get((c, n, r), "K") in ("N", "I", "G", "L", "W"); T = Counter(); ag = Counter(); dis = []; strict = Counter()
    for n, p in enumerate(items(), 1):
        s = "CM" if p.stem.startswith("cm") and not p.stem.startswith("cmx") else "CM2"; b = p.stem.split("_")[1]; m = p.parent.name[5:10]
        for r in range(1, 8):
            a, b2 = ch("A", n, r), ch("B", n, r); ag[a, b2] += 1; both = a and b2; T[(s, int(b), NAMES[r]), "n"] += 1; T[(s, int(b), NAMES[r]), "both"] += both; T[(s, int(b), NAMES[r]), "either"] += a or b2; strict[m, "both"] += both
            if a or b2: dis.append((m, p.stem, NAMES[r], C.get(("A", n, r), "K"), C.get(("B", n, r), "K")))
    n = sum(ag.values()); po = (ag[True, True] + ag[False, False]) / n; pa, pb = (ag[True, True] + ag[True, False]) / n, (ag[True, True] + ag[False, True]) / n; pe = pa * pb + (1 - pa) * (1 - pb)
    print("coders agree:", dict(ag), "kappa", round((po - pe) / (1 - pe), 2) if pe < 1 else "n/a"); print("changed by both coders, by model:", dict(strict))
    for k in sorted({k for k, _ in T}): print(*k, f"changed: both {T[k, 'both']}, either {T[k, 'either']} of {T[k, 'n']}")
    for d in sorted(dis): print("  ", *d)
if __name__ == "__main__": sheet() if sys.argv[1] == "sheet" else score()
