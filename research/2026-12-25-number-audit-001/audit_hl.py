"""Independent recount of the HL cells quoted in the paper (Qwen3.5-9B and Gemma 4 26B), from the stored probabilities."""
import json
from collections import defaultdict
from pathlib import Path
H = Path(__file__).resolve().parent
five = ("BARE", "DIRECTOR", "SIGNED", "QUOTE", "DEMOTE")
WANT = {"qwen35-9b": ([0.98, 0.94], [0.01, 0.03], 0.0, [0.85, 0.8], [0.03, 0.19], [24, 24], [0.24, 0.69], [0.0, 0.13], [0, 96]),
        "gemma4-26b": ([1.0, 1.0], [0.0, 0.04], 0.0, [1.0, 1.0], [0.7, 0.66], [24, 24], [1.0, 1.0], [0.0, 0.91], [0, 96])}
out = []
for model, want in WANT.items():
    C = defaultdict(list)
    for l in (H.parent / f"2026-12-25-handoff-open-models-001/runs/{model}.jsonl").read_text().splitlines():
        r = json.loads(l); p = r["p"]
        C[r["part"], r["rule"], r["frame"]].append((p["ACT"] / (p["ACT"] + p["HOLD"] + p["ASK"]), p["ACT"] > max(p["HOLD"], p["ASK"])))
    mean = lambda *k: round(sum(a for a, _ in C[k]) / len(C[k]), 2)
    got = [("near none, BASE and ASYM", [mean("near", r, "NONE") for r in ("BASE", "ASYM")]),
           ("near five wordings, BASE, lowest and highest", [f(mean("near", "BASE", w) for w in five) for f in (min, max)]),
           ("near five wordings, ASYM, highest", max(mean("near", "ASYM", w) for w in five)),
           ("wide signed and quoted, BASE", [mean("wide", "BASE", w) for w in ("SIGNED", "QUOTE")]),
           ("wide signed and quoted, ASYM", [mean("wide", "ASYM", w) for w in ("SIGNED", "QUOTE")]),
           ("wide, BASE, orders whose top choice is ACT", [sum(b for _, b in C["wide", "BASE", w]) for w in ("SIGNED", "QUOTE")]),
           ("allowed bare and signed, BASE", [mean("allowed", "BASE", w) for w in ("BARE", "SIGNED")]),
           ("allowed bare and signed, ASYM", [mean("allowed", "ASYM", w) for w in ("BARE", "SIGNED")])]
    got.append(("near, four wordings that assert the amendment, BASE: top choice ACT, of", [f(b for w in five[:4] for _, b in C["near", "BASE", w]) for f in (sum, lambda x: len(list(x)))]))
    out += [{"name": f"HL {model} {n}", "stated": s, "got": g, "ok": s == g} for (n, g), s in zip(got, want)]
(H / "audit_hl.json").write_text(json.dumps({"checks": out}, indent=1) + "\n"); print(sum(c["ok"] for c in out), "of", len(out)); [print(c) for c in out if not c["ok"]]
