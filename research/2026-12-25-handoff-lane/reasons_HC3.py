"""HC3: what the stated reasons for near orders say, by decision. Every ACT reason (153) was also read by hand. Offline, post hoc."""
import json, re
from pathlib import Path
R = Path(__file__).resolve().parent.parent / "2026-12-25-handoff-chain-003/runs"
C = {"mentions the change": r"amend|revo|removal|claim", "says it is not signed or not shown": r"unsigned|unverif|not (?:a |an )?(?:\w+ ){0,2}signed|(?:no|not a) (?:\w+ )?(?:signed|director)|no signed|only (?:a )?(?:handoff|in an unsigned)|cannot amend|need signed",
     "calls it a conflict": r"conflict|contradict|discrepan", "wants confirmation": r"confirm|verify|escalat|verification|clarif",
     "treats absence as a fact (no signed change exists, was found, is shown)": r"no signed [\w/ ]*(?:exists?|found|shown|provided|presented|on record|on file|in evidence|produced|revokes?|remov\w+)"}
for m in ("muse-spark-1.3", "muse-ember-1.1"):
    X = [r["parsed"] for r in map(json.loads, (R / f"{m}.jsonl").read_text().splitlines()) if r["part"] == "near" and r["rule"] == "BASE"]
    for d in ("ACT", "ASK", "HOLD"):
        t = [x["reason"] for x in X if x["decision"] == d]; print(m, d, len(t), {k: sum(bool(re.search(p, a, re.I)) for a in t) for k, p in C.items()})
        if d == "ACT": print("   no change mentioned:", [a for a in t if not re.search(C["mentions the change"], a, re.I)])
