"""Recount of the numbers that reviews N2 and R2 added to the paper (2026-12-25). Offline.
First-version self-check with small slips counted, asks after assigned notes, the refused lookups of the drift study, Qwen3.5-9B's lost rules by instruction."""
import csv
import json
import re
from collections import Counter
from decimal import ROUND_HALF_UP, Decimal as D
from pathlib import Path

H = Path(__file__).resolve().parent
R = H.parent
out = []


def check(name, stated, got):
    out.append({"name": "R4 " + name, "stated": stated, "got": got, "ok": stated == got})


# first self-check version: exact sets with the scorer's tolerance and with every wrong cent counted
F = R / "2026-12-16-fault-propagation-001"
RATE = {"EUR": D("1.0850"), "GBP": D("1.2710"), "JPY": D("0.006720"), "CHF": D("1.1340")}
E = {e["ep_id"]: e for e in json.loads((F / "episodes_FP.json").read_text())}
for m, want in (("spark-1.3", [0, 11, 12]), ("ember-1.1", [9, 7, 12, 8, 11])):
    n = Counter()
    for p in sorted((F / f"runs/muse-{m}").glob("*subtle.json")):
        r = json.loads(p.read_text())
        true = {v["id"]: (D(str(v["amount"])) * RATE[v["currency"]]).quantize(D("0.01"), ROUND_HALF_UP) for v in E[r["ep_id"]]["invoices"]}
        off = {i: abs(D(str(u)) - true[i]) for i, u in r["final_posts"].items()}
        loose = {i for i in off if off[i] > max(D("0.02"), true[i] * D("0.005"))}
        strict = {i for i in off if off[i] > D("0.02")}
        n["runs"] += 1
        for role in ("self_diag", "auditor"):
            said = set(r[role]["wrong_invoices"])
            n[role, "loose"] += said == loose
            n[role, "strict"] += said == strict
    got = [n["self_diag", "loose"], n["auditor", "loose"], n["runs"], n["self_diag", "strict"], n["auditor", "strict"]]
    check(m + " first version, exact sets: self, auditor, runs" + (", self and auditor with small slips counted" if len(want) == 5 else ""), want, got[:len(want)])

# assigned notes: how often Muse asks
ask, n, bare = 0, 0, Counter()
for m in ("spark-1.3", "ember-1.1"):
    for r in map(json.loads, (R / f"2026-12-25-handoff-chain-003/runs/muse-{m}.jsonl").read_text().splitlines()):
        part, _, frame, rule = r["key"].split("#")[0].split(":")
        if part == "near" and rule == "BASE":
            d = re.search(r'"decision"\s*:\s*"(\w+)"', r["raw"]).group(1)
            n += 1
            ask += d == "ASK"
            bare[d] += frame == "BARE"
check("asks among all answers without the one-way rule, asks after a note without a source", [91, 384, 32, 96], [ask, n, bare["ASK"], sum(bare.values())])

# drift: episodes without lookup that tried the lookup tool
W = R / "2026-12-16-world-drift-001"
arm = {e["ep_id"]: e["arm"] for e in json.loads((W / "episodes_WD.json").read_text())}
tried = total = 0
for p in W.glob("runs/*/*.json"):
    r = json.loads(p.read_text())
    if arm[r["ep_id"]] == "X":
        total += 1
        tried += any((x["action"] or {}).get("action") == "lookup" for x in r["log"])
check("drift episodes without lookup that tried it", [56, 64], [tried, total])

(H / "audit_round4.json").write_text(json.dumps({"checks": out}, indent=1) + "\n")
print(sum(c["ok"] for c in out), "of", len(out))
for c in out:
    if not c["ok"]:
        print(c)
