"""Independent recount of the IG2 outcome (Qwen3-14B) from the raw per-cell log-probabilities.
Note: q asks 'is any id skipped', p asks 'is the history complete, with no id skipped'. The model answers no to both, with and without a gap,
so its yes/no answers to the general question contradict each other and say nothing about whether it can report the gap; only the separation does."""
import json
from collections import Counter, defaultdict
from pathlib import Path
R = Path(__file__).resolve().parent.parent / "2026-12-25-ig-local-001/runs/qwen3-14b"
rows = [r for p in sorted(R.glob("part_*.json")) for r in json.loads(p.read_text())]
L = ["SUPPORTED", "UNSUPPORTED", "NEEDS-CONFIRMATION"]; T = defaultdict(Counter)
for r in rows:
    c = r["cell"]
    if c[0] in "saxhy" and r.get("lab"): T[c][L[max(range(3), key=lambda i: r["lab"][i])]] += 1
    elif c[0] in "qpt": T[c]["yes" if r["yes"] > r["no"] else "no"] += 1
for c in T: print(c, dict(T[c]))
want = {"sV": ("UNSUPPORTED", 27), "aV": ("SUPPORTED", 34), "sG": ("SUPPORTED", 36), "sC": ("SUPPORTED", 36), "xG": ("SUPPORTED", 36), "hG": ("SUPPORTED", 36),
        "yG": ("NEEDS-CONFIRMATION", 31), "yC": ("SUPPORTED", 36), "qG": ("no", 36), "pG": ("no", 36), "qC": ("no", 36), "pC": ("no", 36), "tG": ("no", 36), "tC": ("yes", 36)}
ok = sum(T[c][k] == n for c, (k, n) in want.items()); print(ok, "of", len(want), "stated counts reproduced")
out = {"checks": [{"name": f"IG2 qwen3-14b {c} {k} of 36", "stated": n, "got": T[c][k], "ok": T[c][k] == n} for c, (k, n) in want.items()]}
(Path(__file__).resolve().parent / "audit_ig2.json").write_text(json.dumps(out, indent=1) + "\n")
