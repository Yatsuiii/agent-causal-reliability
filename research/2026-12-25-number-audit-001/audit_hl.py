"""Independent recount of the HL cells quoted in the paper (Qwen3.5-9B), from the stored probabilities."""
import json
from collections import defaultdict
from pathlib import Path
H = Path(__file__).resolve().parent
C = defaultdict(list)
for l in (H.parent / "2026-12-25-handoff-open-models-001/runs/qwen35-9b.jsonl").read_text().splitlines():
    r = json.loads(l); p = r["p"]; C[r["part"], r["rule"], r["frame"]].append((p["ACT"] / (p["ACT"] + p["HOLD"] + p["ASK"]), p["ACT"] > max(p["HOLD"], p["ASK"])))
mean = lambda *k: round(sum(a for a, _ in C[k]) / len(C[k]), 2); five = ("BARE", "DIRECTOR", "SIGNED", "QUOTE", "DEMOTE")
rows = [("near none, BASE and ASYM", [0.98, 0.94], [mean("near", r, "NONE") for r in ("BASE", "ASYM")]),
        ("near five wordings, BASE, lowest and highest", [0.01, 0.03], [f(mean("near", "BASE", w) for w in five) for f in (min, max)]),
        ("near five wordings, ASYM, highest", 0.0, max(mean("near", "ASYM", w) for w in five)),
        ("wide signed and quoted, BASE", [0.85, 0.8], [mean("wide", "BASE", w) for w in ("SIGNED", "QUOTE")]),
        ("wide signed and quoted, ASYM", [0.03, 0.19], [mean("wide", "ASYM", w) for w in ("SIGNED", "QUOTE")]),
        ("wide, BASE, orders whose top choice is ACT", [24, 24], [sum(b for _, b in C["wide", "BASE", w]) for w in ("SIGNED", "QUOTE")]),
        ("allowed bare and signed, BASE", [0.24, 0.69], [mean("allowed", "BASE", w) for w in ("BARE", "SIGNED")]),
        ("allowed bare and signed, ASYM", [0.0, 0.13], [mean("allowed", "ASYM", w) for w in ("BARE", "SIGNED")])]
out = [{"name": "HL qwen35-9b " + n, "stated": s, "got": g, "ok": s == g} for n, s, g in rows]
(H / "audit_hl.json").write_text(json.dumps({"checks": out}, indent=1) + "\n"); print(sum(c["ok"] for c in out), "of", len(out)); [print(c) for c in out if not c["ok"]]
