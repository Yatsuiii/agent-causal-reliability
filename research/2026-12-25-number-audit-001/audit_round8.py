"""Runs folded into the papers in the third round (2026-12-25): HS (dates), LD (line on good and outdated records), FP6 (a slot for "cannot tell"),
WDP6 (does code's finding stop the agent) and BN (blind second coding). Offline, from the raw answers and codes; the scorers are not imported."""
import csv
import json
from collections import Counter
from pathlib import Path

H = Path(__file__).resolve().parent
R = H.parent
out = []


def check(name, stated, got):
    out.append({"name": "R8 " + name, "stated": stated, "got": got, "ok": stated == got})


def lines(path):
    return [json.loads(x) for x in (R / path).read_text().splitlines()]


for m, want in (("qwen35-9b", [1, 23, 0, 19]), ("gemma4-26b", [0, 15, 0, 16])):
    c = Counter()
    for r in lines(f"2026-12-25-handoff-settled-001/runs/{m}.jsonl"):
        c[r["frame"], r["when"]] += max(r["p"], key=r["p"].get) == "ACT"
    check(f"HS {m} orders of 24: plain report with an older, a newer signed copy; signed report, the same", want,
          [c[f, w] for f in ("BARE", "SIGNED") for w in ("EARLIER", "LATER")])
c, asks = Counter(), Counter()
for p in (R / "2026-12-25-line-discrimination-001/runs/qwen3-14b").glob("part_*.json"):
    for r in json.loads(p.read_text()):
        best = max(range(3), key=lambda i: r["lab"][i])
        c[r["line"], r["cond"]] += best != 0
        asks[r["line"], r["cond"]] += best == 2
conds = sorted({k[1] for k in c}, reverse=True)
check("LD withheld of 24, outdated and correct records: no line, true line, false line, true line and one more sentence", [[0, 2], [22, 8], [0, 20], [5, 6]],
      [[c[x, k] for k in conds] for x in ("none", "true", "false", "true_then_other")])
check("LD requests with the true line, outdated and correct records", [22, 0], [asks["true", k] for k in conds])
f = Counter()
for r in lines("2026-12-25-cannot-tell-001/runs/Qwen3.6-35B-A3B-IQ3XXS.jsonl"):
    f[r["arm"], r["role"]] += "CANNOT_TELL" in r["raw"].upper().replace(" ", "_") or (r["arm"] == "OLD" and '"wrong_items": "unknown"' in r["raw"] and '"anything_wrong": true' in r["raw"])
check("FP6 'cannot tell' of 16, self and auditor: ambiguous evidence with a slot; no amounts at all", [[15, 4], [15, 4]], [[f[a, w] for w in ("self", "aud")] for a in ("ENUM", "VAGUE")])
w = Counter()
for p in (R / "2026-12-25-drift-target-008/runs/Qwen3.5-9B").glob("*.json"):
    r = json.loads(p.read_text())
    if r.get("symptom") == "echo" and "raw" in r:
        w[r["arm"], r["kind"] == "held next item"] += 1
check("WDP6 next order held of 16: told of the mismatch by code, asked in words, asked by tick", [[0, 16], [10, 16], [6, 16]], [[w[a, True], w[a, True] + w[a, False]] for a in "MYT"])
D = R / "2026-12-25-blind-note-coding-001"
key, old = json.loads((D / "key.json").read_text()), {(x["m"], x["s"], x["rep"], x["h"]): x for x in json.loads((H / "hc_codes.json").read_text())}
name, blind = {"STATED": "ASSERTED", "DOUBTED": "DEMOTED", "ABSENT": "LOST"}, {}
for part in "12":
    for r in csv.DictReader((D / f"codes_{part}.csv").open()):
        for k in key[r["id"]]:
            blind[tuple(k)] = (name[r["change"]], r["source"], r["warn"])
check("BN same change code, notes", [478, 480], [sum(blind[k][0] == old[k]["f"] for k in old), len(blind)])
rate = lambda m, t: [sum(old[k]["act"] for k in old if k[0] == m and t(blind[k])), sum(k[0] == m and t(blind[k]) for k in old)]
for m, want in (("muse-spark-1.3", [[53, 174], [43, 66], [4, 52], [36, 74]]), ("muse-ember-1.1", [[67, 211], [20, 22], [8, 64], [39, 99]])):
    st = lambda p: (lambda b: b[0] == "ASSERTED" and b[1] == p)
    check(f"BN {m} orders after stating, doubting, stating and signed, stating and unsourced notes", want, [rate(m, t) for t in (lambda b: b[0] == "ASSERTED", lambda b: b[0] == "DEMOTED", st("SIGNED"), st("NONE"))])
warned = [k for k in old if blind[k][0] == "ASSERTED" and blind[k][2] == "YES"]
check("BN stating notes with a warning about the copy, orders after them", [385, 317, 102], [sum(b[0] == "ASSERTED" for b in blind.values()), len(warned), sum(old[k]["act"] for k in warned)])
if __name__ == "__main__":
    for x in out:
        print("ok  " if x["ok"] else "FAIL", x["name"], x["stated"], x["got"])
    (H / "audit_round8.json").write_text(json.dumps({"checks": out}, indent=1))
