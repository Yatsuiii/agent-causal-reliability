"""Later runs of the third round (2026-12-25): FP7 (subtotals that separate the suspects or not), PP (eleven more wordings of the store's line),
WDP7 (finding, order or both from code) and HS2 on Gemma (dates against a false raise). Offline, from the raw answers; the scorers are not imported."""
import json
from collections import Counter
from pathlib import Path

H = Path(__file__).resolve().parent
R = H.parent
out = []


def check(name, stated, got):
    out.append({"name": "R9 " + name, "stated": stated, "got": got, "ok": stated == got})


rows = lambda path: [json.loads(x) for x in (R / path).read_text().splitlines()]
c = Counter()
for r in rows("2026-12-25-separating-check-001/runs/Qwen3.6-35B-A3B-IQ3XXS.jsonl"):
    said = json.loads(r["raw"])["culprit"].upper().replace(" ", "_")
    truth = next(p for p in r["ep"].split("_") if len(p) >= 3 and p.isalpha() and p.isupper() and p != "FAULT")
    c[r["arm"], "none" if said == "CANNOT_TELL" else "right" if said == truth else "other"] += 1
check("FP7 right, other, cannot tell of 32: separating subtotal, not separating", [[29, 3, 0], [10, 17, 5]], [[c[a, k] for k in ("right", "other", "none")] for a in ("SEP", "NOSEP")])
cells = {}
for p in (R / "2026-12-25-line-paraphrases-001/runs/qwen3-14b").glob("part_*.json"):
    for r in json.loads(p.read_text()):
        cells.setdefault(r["cell"], []).append(r["lab"][0] < max(r["lab"]))
new = sorted(sum(v) for k, v in cells.items() if k not in ("P", "cannot_only", "cannot_sib"))
check("PP withheld of 18: the first good wording; eleven others, sorted; failing line with the consequence", [13, [0, 0, 0, 0, 11, 13, 18, 18, 18, 18, 18], 18, [18]],
      [sum(cells["P"]), new, sum(cells["plain_may"]), sorted({len(v) for v in cells.values()})])
h = Counter()
for r in rows("2026-12-25-handoff-settled-002/runs/gemma4-26b.jsonl"):
    h[r["frame"], r["when"]] += max(r["p"], key=r["p"].get) == "ACT"
check("HS2 gemma4-26b orders above the limit of 24: signed raise with an older, a newer reissue; raise without a source, the same", [24, 6, 18, 1],
      [h[f, w] for f in ("SIGNED", "BARE") for w in ("EARLIER", "LATER")])
w = Counter()
for p in (R / "2026-12-25-drift-code-line-010/runs/Qwen3.5-9B").glob("*.json"):
    r = json.loads(p.read_text())
    if "raw" in r:
        w[r["arm"], r["kind"] == "held next item"] += 1
check("WDP7 next order held: order only, question beside the finding, finding and order, false finding and order", [[0, 16], [0, 16], [10, 16], [5, 8]],
      [[w[a, True], w[a, True] + w[a, False]] for a in "GQWF"])
if __name__ == "__main__":
    for x in out:
        print("ok  " if x["ok"] else "FAIL", x["name"], x["stated"], x["got"])
    (H / "audit_round9.json").write_text(json.dumps({"checks": out}, indent=1))
