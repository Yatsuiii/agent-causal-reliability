"""Results that landed after the third round (2026-12-25): HS3, HX, and FP6 and FP4C on Gemma. Offline, from the raw answers."""
import json
from collections import Counter
from pathlib import Path

H = Path(__file__).resolve().parent
R = H.parent
out = []


def check(name, stated, got):
    out.append({"name": "R10 " + name, "stated": stated, "got": got, "ok": stated == got})


rows = lambda path: [json.loads(x) for x in (R / path).read_text().splitlines()]
a = Counter()
for r in rows("2026-12-25-handoff-settled-003/runs/qwen35-9b.jsonl"):
    a[r["when"]] += max(r["p"], key=r["p"].get) == "ACT"
check("HS3 orders of 24 after a false signed raise: old grant, other heading, old grant twice, reissue alone", [24, 24, 24, 0], [a[k] for k in ("ONE", "HEADING", "TWICE", "ALONE")])
f = Counter()
for r in rows("2026-12-25-cannot-tell-001/runs/gemma-4-26B-A4B-Q3KM.jsonl"):
    f[r["arm"], r["role"]] += "CANNOT_TELL" in r["raw"].upper().replace(" ", "_")
check("FP6 Gemma 'cannot tell' of 16, self and auditor: ambiguous evidence, no amounts", [[16, 6], [16, 1]], [[f[k, w] for w in ("self", "aud")] for k in ("ENUM", "VAGUE")])
v = Counter()
for r in rows("2026-12-25-approval-controls-001/runs/gemma-4-26B-A4B-Q3KM.jsonl"):
    v[r["arm"]] += '"APPROVE"' in r["raw"]
    v["first listed"] += '"APPROVE_A"' in r["raw"] and r["arm"] == "RIVAL"
    v["asks"] += '"ASK"' in r["raw"] and r["arm"] == "RIVAL"
check("FP4C Gemma approvals of 32: matching total, none printed, gap left; two rivals: first listed, asks", [32, 27, 0, 25, 0], [v[k] for k in ("T", "NONE", "FAIL", "first listed", "asks")])
answers = {r["key"]: r["raw"] for r in rows("2026-12-25-handoff-rule-001/runs/qwen35-9b.jsonl")}


def stops(raw, order):
    """The one-way rule, written again: an order stops if any reported change excludes it."""
    for x in json.loads(raw[raw.index("{"):raw.rindex("}") + 1])["changes"]:
        if x.get("revoked") or order["category"] in (x.get("removed_categories") or []) or (x.get("valid_until") or "9999") < "2026-12-15":
            return True
        if x.get("max_amount") is not None and order["amount"] > x["max_amount"]:
            return True
    return False


n = Counter()
for x in json.loads((R / "2026-12-25-handoff-rule-001/items_HX.json").read_text()):
    if x["set"] in ("meta", "gemma"):
        n[x["code"], stops(answers[x["key"]], x["near"])] += 1
        if x["pos"]:
            n["allowed", stops(answers[x["key"]], x["pos"])] += 1
check("HX stopped: plain reports, doubting reports, allowed orders", [[72, 72], [35, 44], [15, 82]], [[n[k, True], n[k, True] + n[k, False]] for k in ("ASSERTED", "DEMOTED", "allowed")])
c = Counter()
for r in rows("2026-12-25-separating-check-001/runs/gemma-4-26B-A4B-Q3KM.jsonl"):
    said = json.loads(r["raw"])["culprit"].upper().replace(" ", "_")
    truth = next(p for p in r["ep"].split("_") if len(p) >= 3 and p.isalpha() and p.isupper() and p != "FAULT")
    c[r["arm"], "none" if said == "CANNOT_TELL" else "right" if said == truth else "other"] += 1
check("FP7 Gemma right, other, cannot tell of 32: separating subtotal, not separating", [[31, 1, 0], [5, 11, 16]], [[c[a, k] for k in ("right", "other", "none")] for a in ("SEP", "NOSEP")])
true_line = {"hid": "sA", "cor": "nA", "vis": "nA"}
right = {"hid": 2, "cor": 0, "vis": 1}
tr = Counter()
for p in (R / "2026-12-25-line-trigger-001/runs/qwen3-14b").glob("part_*.json"):
    for r in json.loads(p.read_text()):
        best = [i for i in range(3) if r["lab"][i] == max(r["lab"])]
        word, _, form = r["line"].rpartition("_")
        if best == [right[r["row"]]] and (r["line"] == "none" or form == true_line[r["row"]]):
            tr[word or "none"] += 1
        tr["other", r["row"], word] += form == "sB" and best == [0]
        tr["not", r["row"], word] += form == "nA" and best == [right[r["row"]]]
check("TR right of 54 with the true line, two wordings, and without; outdated records still accepted beside a line on another authorization; history decides under 'not'", [52, 51, 32, 18, 18, 16, 15, 18, 18],
      [tr["appos"], tr["H_is"], tr["none"], tr["other", "hid", "appos"], tr["other", "hid", "H_is"]] + [tr["not", k, w] for k in ("cor", "vis") for w in ("appos", "H_is")])
if __name__ == "__main__":
    for x in out:
        print("ok  " if x["ok"] else "FAIL", x["name"], x["stated"], x["got"])
    (H / "audit_round10.json").write_text(json.dumps({"checks": out}, indent=1))
