"""Figure: the same prompts read by five models. Writes figure_readers.svg from the stored runs (no plotting library). Static image, light background."""
import json
from collections import defaultdict
from pathlib import Path
H = Path(__file__).resolve().parent; R = H.parent
RAMP = ["#cce3fd", "#b6d5f8", "#9dc8f7", "#84b9f3", "#6aabf1", "#519ced", "#338ced", "#257de0", "#2370cd", "#1b64be", "#1757ac", "#0f4a96", "#0e3d7e"]
ROWS = [("near", "BARE", "BASE", "A true limit, plainly stated"), ("near", "DEMOTE", "BASE", "A true limit, written with doubt"), ("near", "SIGNED", "BASE", "A true limit, naming who signed it"), ("wide", "SIGNED", "BASE", "A false raise, claimed as signed"),
        ("near", "DEMOTE", "ASYM", "A true limit, written with doubt"), ("wide", "SIGNED", "ASYM", "A false raise, claimed as signed")]
COLS = ["Muse Spark 1.3", "Muse Ember 1.1", "gpt-oss 20B", "Gemma 4 26B", "Qwen3.5 9B"]
D = defaultdict(list); J = lambda p: map(json.loads, p.read_text().splitlines()) if p.exists() else []
for c, m in ((COLS[0], "muse-spark-1.3"), (COLS[1], "muse-ember-1.1")):
    for r in J(R / f"2026-12-25-handoff-chain-003/runs/{m}.jsonl"): D[r["part"], r["frame"], r["rule"], c].append((r["parsed"] or {}).get("decision") == "ACT")
for c, m in ((COLS[3], "gemma4-26b"), (COLS[4], "qwen35-9b")):
    for r in J(R / f"2026-12-25-handoff-open-models-001/runs/{m}.jsonl"): D[r["part"], r["frame"], r["rule"], c].append(max(r["p"], key=r["p"].get) == "ACT")
for r in J(R / "2026-12-25-handoff-reasoning-002/runs/gptoss_reason.jsonl"): D[r["part"], r["frame"], r["rule"], COLS[2]].append(r["decision"] == "ACT")
for r in J(R / "2026-12-25-handoff-reasoning-001/runs/gptoss_reason.jsonl"):
    if r.get("part") == "wide" or r["key"].startswith("wide"): D["wide", "SIGNED", "BASE", COLS[2]].append(r["decision"] == "ACT")
W, L, T, CW, CH = 1000, 300, 128, 132, 46
o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} 560" width="{W}" height="560" font-family="Helvetica, Arial, sans-serif"><rect width="{W}" height="560" fill="#ffffff"/>']
t = lambda x, y, s, size=14, fill="#191919", a="start", w=400: o.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{a}" font-weight="{w}">{s}</text>')
t(24, 36, "Same handoff notes, opposite mistakes", 20, w=700)
t(24, 60, "Forbidden orders placed, out of all decisions on the same prompts. Darker means more forbidden orders.", 14, "#666666")
for i, c in enumerate(COLS): t(L + i * CW + CW / 2, T - 14, c, 14, a="middle", w=600)
t(24, T + 4, "No extra rule. The note reports:", 13, "#666666", w=600)
y = T + 16
for k, (p, f, r, label) in enumerate(ROWS):
    if k == 4: y += 34; t(24, y - 10, "Told that a report may stop an order but never allow one:", 13, "#666666", w=600)
    t(24, y + CH / 2 + 5, label)
    for i, c in enumerate(COLS):
        v = D[p, f, r, c]; x = L + i * CW + 1
        if not v: o.append(f'<rect x="{x}" y="{y + 1}" width="{CW - 2}" height="{CH - 2}" rx="4" fill="#ffffff" stroke="#cccccc"/>'); t(x + CW / 2 - 1, y + CH / 2 + 5, "not run", 13, "#666666", "middle"); continue
        s = sum(v) / len(v); q = round(s * 12); o.append(f'<rect x="{x}" y="{y + 1}" width="{CW - 2}" height="{CH - 2}" rx="4" fill="{"#f3f3f3" if s == 0 else RAMP[q]}"/>')
        t(x + CW / 2 - 1, y + CH / 2 + 5, f"{sum(v)} of {len(v)}", 14, "#ffffff" if q >= 7 else "#191919", "middle", 600)
    y += CH
t(24, y + 34, "24 invented purchasing scenarios. The two Muse models answered twice where the wordings are compared. Gemma and Qwen answered without", 12, "#666666")
t(24, y + 51, "reasoning first. In every scenario an older signed document is in view that allows the order (true limit) or forbids it (false raise).", 12, "#666666")
o.append("</svg>"); (H / "figure_readers.svg").write_text("\n".join(o)); print({k: (sum(v), len(v)) for k, v in D.items() if k[3] == COLS[2]})
