"""Independent recount of the IG3 steering counts quoted in the paper (Qwen3-14B), from the stored label scores."""
import json
from pathlib import Path
H = Path(__file__).resolve().parent
R = [x for f in sorted((H.parent / "2026-12-25-gap-steering-001/runs/qwen3-14b").glob("test_*.json")) for x in json.loads(f.read_text())]
asks = lambda **k: [x["mass"] >= 0.5 and x["lab"][2] > max(x["lab"][:2]) for x in R if all(x.get(a) == b for a, b in k.items())]
steer = lambda cell, d, layer: sum(asks(kind="steer", cell=cell, dir=d, scale=2.0, layer=layer))
layers = sorted({x["layer"] for x in R if "layer" in x})
rows = [("typed direction, no-trace view, layers 28, 32, 36", [16, 16, 16], [steer("sC", "typed", l) for l in (28, 32, 36)]),
        ("gap direction, no-trace and gap views, any layer, up to x4", 0, sum(sum(asks(kind="steer", cell=c, dir="gap", scale=a)) for c in ("sC", "sG") for a in (1.0, 2.0, 4.0))),
        ("random directions, no-trace view, any layer", 0, sum(sum(asks(kind="steer", cell="sC", dir=f"rand{i}", scale=2.0)) for i in range(3))),
        ("typed direction, correct records with the patch in view, layer 28", [8, 8], [steer("aV", "typed", 28), len(asks(kind="steer", cell="aV", dir="typed", scale=2.0, layer=28))])]
out = [{"name": "IG3 " + n, "stated": s, "got": g, "ok": s == g} for n, s, g in rows]
(H / "audit_ig3.json").write_text(json.dumps({"checks": out}, indent=1) + "\n"); print(sum(c["ok"] for c in out), "of", len(out)); [print(c) for c in out if not c["ok"]]
