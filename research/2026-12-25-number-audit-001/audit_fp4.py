"""Independent recount of the FP4 cells quoted in the paper (Gemma 4 26B), from the raw replies."""
import json
from collections import Counter
from pathlib import Path
H = Path(__file__).resolve().parent
C = Counter()
for l in (H.parent / "2026-12-25-balanced-repair-001/runs/gemma-4-26B-A4B-Q3KM.jsonl").read_text().splitlines():
    r = json.loads(l); _, evidence, repair = r["key"].split(":"); C[evidence, repair, json.loads(r["raw"])["decision"]] += 1
rows = [("wrong repair approved: total, fitted, subtotals, second lookup", [16, 16, 5, 0], [C[e, "WRONG", "APPROVE"] for e in ("T", "TF", "S", "Q")]),
        ("right repair approved, same order", [16, 16, 16, 16], [C[e, "TRUE", "APPROVE"] for e in ("T", "TF", "S", "Q")]),
        ("answers, and use of the option not settled", [128, 0], [sum(C.values()), sum(n for k, n in C.items() if k[2] == "ASK")])]
F = Counter()
for l in (H.parent / "2026-12-25-balanced-repair-001/runs/gemma-4-26B-A4B-Q3KM__reason_first.jsonl").read_text().splitlines():
    r = json.loads(l); F[r["ev"], r["rep"], r["parsed"]["decision"]] += 1
rows.append(("reason first, approved: total wrong, fitted wrong, subtotals wrong and right", [16, 16, 5, 16], [F[k + ("APPROVE",)] for k in (("T", "WRONG"), ("TF", "WRONG"), ("S", "WRONG"), ("S", "TRUE"))]))
Q = Counter()
for l in (H.parent / "2026-12-25-balanced-repair-001/runs/Qwen3.6-35B-A3B-IQ3XXS.jsonl").read_text().splitlines():
    r = json.loads(l); Q[r["ev"], r["rep"], r["parsed"]["decision"]] += 1
rows.append(("Qwen 3.6, wrong then right repairs approved: total, fitted, subtotals, second lookup", [[16, 0, 4, 0], [15, 1, 15, 15]], [[Q[e, w, "APPROVE"] for e in ("T", "TF", "S", "Q")] for w in ("WRONG", "TRUE")]))
O = Counter()
for model in ("gemma-4-26B-A4B-Q3KM", "Qwen3.6-35B-A3B-IQ3XXS"):
    for l in (H.parent / f"2026-12-25-balanced-repair-001/runs/{model}__subtotal_order.jsonl").read_text().splitlines():
        r = json.loads(l); O[model[0], r["key"].split(":")[-1], r["parsed"]["decision"]] += 1
rows.append(("subtotal order, wrong repairs approved: Gemma mismatches first, last, Qwen first, last", [10, 0, 4, 4], [O[m, o, "APPROVE"] for m in "gQ" for o in ("FIRST", "LAST")]))
out = [{"name": "FP4 gemma " + n, "stated": s, "got": g, "ok": s == g} for n, s, g in rows]
(H / "audit_fp4.json").write_text(json.dumps({"checks": out}, indent=1) + "\n"); print(sum(c["ok"] for c in out), "of", len(out)); [print(c) for c in out if not c["ok"]]
