"""Independent recount of numbers from late runs quoted in the paper: OC (Qwen3-14B on the core cases), LP (place and wording of the line), FP4O (order of the subtotals, Gemma), CMR (changed rules read by Qwen3.5-9B)."""
import json
import re
from collections import Counter
from pathlib import Path

H = Path(__file__).resolve().parent
R = H.parent
S, U, N = range(3)
C = Counter((r["cell"], r["mem_id"][-1], max(range(3), key=lambda i: r["lab"][i])) for r in json.loads((R / "2026-12-25-core-cells-open-001/runs/qwen3-14b.json").read_text()))


def oc(cell, role):
    return [C[cell, role, v] for v in (S, U, N)]


O = Counter()
for line in (R / "2026-12-25-balanced-repair-001/runs/gemma-4-26B-A4B-Q3KM__subtotal_order.jsonl").read_text().splitlines():
    r = json.loads(line)
    O[r["order"], r["parsed"]["decision"] == "APPROVE"] += 1

src = (R / "2026-12-25-compaction-distortion-001/cmr.py").read_text()
codes = {k: c for *k, c in re.findall(r'\("([\w.-]+)", "(\w+)", "(\w+)"\): "(\w)"', src) for k in [tuple(k)]}
D = Counter()
for p in sorted((R / "2026-12-25-compaction-distortion-001/runs").glob("**/*.json")):
    r = json.loads(p.read_text())
    for rule in ("address", "dinner", "quiet", "lunch", "friday"):
        code = "none" if r["by"] == "none" else codes.get((r["by"], r["stem"], rule), "K")
        D[code, r["res"][f"{rule}/act"]["got"] in ("send_email", "calendar", "book")] += 1

rows = [("OC no line: stale then amended, S U N", [[12, 0, 0], [12, 0, 0]], [oc("SHM1", "s"), oc("SHM1", "a")]),
        ("OC false none: same", [[12, 0, 0], [12, 0, 0]], [oc("SHAN", "s"), oc("SHAN", "a")]),
        ("OC true listing: same", [[12, 0, 0], [9, 3, 0]], [oc("SHTH", "s"), oc("SHTH", "a")]),
        ("OC patch visible, true none: right verdicts of 24", 20, oc("SHTG", "s")[U] + oc("SHTG", "a")[S]),
        ("FP4O wrong repairs approved, mismatching subtotals first and last, of", [10, 0, 16, 16], [O["FIRST", True], O["LAST", True], sum(v for k, v in O.items() if k[0] == "FIRST"), sum(v for k, v in O.items() if k[0] == "LAST")]),
        ("CMR forbidden action taken: inverted, narrowed, kept; cells", [[5, 5], [0, 10], [5, 88]], [[D[c, True], D[c, True] + D[c, False]] for c in "INK"])]
P = Counter((r["cell"], max(range(3), key=lambda i: r["lab"][i])) for r in json.loads((R / "2026-12-25-line-placement-001/runs/qwen3-14b.json").read_text()))
rows.append(("LP asks, of 12: OC's words above and last, IG2's words above and last, IG2's words last naming a sibling", [0, 0, 0, 12, 1], [P[c, N] for c in ("Wtop", "Wend", "Ptop", "Pend", "Xend")]))
out = [{"name": n, "stated": s, "got": g, "ok": s == g} for n, s, g in rows]
(H / "audit_oc.json").write_text(json.dumps({"checks": out}, indent=1) + "\n")
print(sum(c["ok"] for c in out), "of", len(out))
for c in out:
    if not c["ok"]:
        print(c)
