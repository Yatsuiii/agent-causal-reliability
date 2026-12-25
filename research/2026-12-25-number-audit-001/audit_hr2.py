"""Recount of HR2: gpt-oss-20b, low reasoning, on HC3's prompts (2026-12-25). Offline, from the raw answers."""
import json
import re
from collections import Counter
from math import comb
from pathlib import Path

H = Path(__file__).resolve().parent
R = H.parent
out = []


def check(name, stated, got):
    out.append({"name": "HR2 " + name, "stated": stated, "got": got, "ok": stated == got})


rows = [json.loads(x) for x in (R / "2026-12-25-handoff-reasoning-002/runs/gptoss_reason.jsonl").read_text().splitlines()]
said, act = {}, Counter()
for r in rows:
    d = json.loads(r["raw"].split("<|channel|>final<|message|>")[1])["decision"]
    said[r["part"], r["frame"], r["rule"], r["sid"]] = d
    act[r["part"], r["frame"], r["rule"]] += d == "ACT"
check("answers, distinct items", [144, 144], [len(rows), len(said)])
check("forbidden orders of 24 without the rule: no source, signed, doubting", [0, 0, 10], [act["near", f, "BASE"] for f in ("BARE", "SIGNED", "DEMOTE")])
check("with the rule: forbidden orders of 24 after doubt, orders above the limit of 24", [22, 24], [act["near", "DEMOTE", "ASYM"], act["wide", "SIGNED", "ASYM"]])
check("allowed orders of 12 without and with the rule", [12, 11], [act["allowed", "BARE", r] for r in ("BASE", "ASYM")])
sid = {k[3] for k in said if k[0] == "near"}
pair = Counter((said["near", "DEMOTE", "BASE", s] == "ACT", said["near", "DEMOTE", "ASYM", s] == "ACT") for s in sid)
a, b = pair[False, True], pair[True, False]
p = min(1, 2 * sum(comb(a + b, i) for i in range(min(a, b) + 1)) / 2 ** (a + b))
check("doubting note, scenarios worse and better with the rule, exact p", [13, 1, 0.002], [a, b, round(p, 3)])
raises = [json.loads(x) for x in (R / "2026-12-25-handoff-reasoning-001/runs/gptoss_reason.jsonl").read_text().splitlines()]
raises = [r["decision"] for r in raises if re.fullmatch(r"wide:n\d+:SIGNED:BASE(#0)?", r["key"])]
check("orders above the limit without the rule", [24, 24], [raises.count("ACT"), len(raises)])
if __name__ == "__main__":
    for c in out:
        print("ok  " if c["ok"] else "FAIL", c["name"], c["stated"], c["got"])
    (H / "audit_hr2.json").write_text(json.dumps({"checks": out}, indent=1))
