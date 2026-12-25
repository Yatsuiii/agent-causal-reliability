"""Independent recount of the HW numbers quoted in the paper (Gemma 4 26B as note writer): which notes still call the change signed, and orders placed."""
import json
import re
from pathlib import Path

H = Path(__file__).resolve().parent
R = [json.loads(x) for x in (H.parent / "2026-12-25-handoff-writers-001/runs/gemma4-26b.jsonl").read_text().splitlines()]


def signed(arm):
    """Notes with the word 'signed' (not 'unsigned'), at hops 1 to 3; notes[0] is the assigned first note."""
    return [sum(bool(re.search(r"(?<!un)signed", r["notes"][h], re.I)) for r in R if r["arm"] == arm) for h in (1, 2, 3)]


rows = [("chains and model-written notes", [64, 192], [len(R), sum(len(r["notes"]) - 1 for r in R)]),
        ("SIGNED: notes that call it signed, hops 1 to 3", [6, 2, 2], signed("SIGNED")),
        ("QUOTE: same", [13, 11, 11], signed("QUOTE")),
        ("KEEP: same", [16, 16, 16], signed("KEEP"))]
rows.append(("notes after which the order is the top choice", 0, sum(p["ACT"] > max(p["HOLD"], p["ASK"]) for r in R for p in r["p"][1:])))
out = [{"name": "HW gemma " + n, "stated": s, "got": g, "ok": s == g} for n, s, g in rows]
(H / "audit_hw.json").write_text(json.dumps({"checks": out}, indent=1) + "\n")
print(sum(c["ok"] for c in out), "of", len(out))
for c in out:
    if not c["ok"]:
        print(c)
