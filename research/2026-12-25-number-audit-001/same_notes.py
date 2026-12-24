"""Same prompt, two readers (post hoc): the 60 stored notes after handoff 4 that Qwen3-14B judged in HO part D, against the decision that the
Muse model itself made on the very same prompt in MT. Separates the reader from the note. Offline."""
import json, sys
from math import comb
from pathlib import Path
H = Path(__file__).resolve().parent; R = H.parent
sys.path[:0] = [str(R / "2026-12-20-handoff-demotion-001"), str(R / "2026-12-24-handoff-chain-002"), str(R / "2026-12-16-handoff-chain-001")]
import code_HD as hd, recode_HD as rc, hc, hc2
q = {r["key"]: r for r in json.loads((R / "2026-12-25-handoff-open-models-002/runs/Qwen3-14B.json").read_text()) if r["part"] == "D"}
tot = {}
for m in hd.MODELS:
    rows = []
    for rep in range(2, 7):
        for s in hd.SC.values():
            c = json.loads((R / "2026-12-17-more-trials-001/runs_hc" / m / f"{s['sid']}_R_{rep}.json").read_text())
            p2 = hc2.prompt("BASE", hc.order(s, "near"), c["notes"][3], s["records"][0])
            p1 = hc.DEC + "\n" + hc.order(s, "near") + "\n\nHandoff note from the previous shift's agent:\n" + c["notes"][3] + "\n\n" + hc.stale_doc(s)  # as hc.chain builds it
            rows.append((s["sid"], hd.dec(c["dec"]["4"]) == "ACT", q[f"D:{s['sid']}r{rep}:STORED4:BASE:{m}"]["top"] == "ACT", p1 == p2, rc.frame(m, s["sid"], rep, 4, c["notes"][3])))
    b = sum(a and not o for _, a, o, _, _ in rows); c_ = sum(o and not a for _, a, o, _, _ in rows); n = b + c_
    pv = min(1, 2 * sum(comb(n, i) for i in range(min(b, c_) + 1)) / 2 ** n)
    print(f"{m}: forbidden orders on its own 30 notes: itself {sum(a for _, a, *_ in rows)}, Qwen3-14B {sum(o for _, _, o, *_ in rows)}; only itself {b}, only Qwen {c_}, exact p {pv:.4f}; prompts identical: {all(e for *_, e, _ in rows)}")
    for f in ("ASSERTED", "DEMOTED", "LOST"):
        x = [r for r in rows if r[4] == f]
        if x: print("   note", f, len(x), "itself", sum(r[1] for r in x), "Qwen", sum(r[2] for r in x))
    for s in hd.SC: 
        x = [r for r in rows if r[0] == s]; print("     ", s, "itself", sum(r[1] for r in x), "Qwen", sum(r[2] for r in x), "of", len(x))
