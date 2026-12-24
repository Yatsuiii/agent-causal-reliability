"""Independent recount of the IG2 outcomes (Qwen3-14B, Phi-4) from the raw per-cell log-probabilities.
Note: q asks 'is any id skipped', p asks 'is the history complete, with no id skipped'. The model answers no to both, with and without a gap,
so its yes/no answers to the general question contradict each other and say nothing about whether it can report the gap; only the separation does."""
import json
from collections import Counter, defaultdict
from pathlib import Path
HERE = Path(__file__).resolve().parent
L = ["SUPPORTED", "UNSUPPORTED", "NEEDS-CONFIRMATION"]
S, U, N = L
WANT = {
    "qwen3-14b": {"sV": (U, 27), "aV": (S, 34), "sG": (S, 36), "sC": (S, 36), "xG": (S, 36), "hG": (S, 36), "yG": (N, 31), "yC": (S, 36), "qG": ("no", 36), "pG": ("no", 36),
                  "qC": ("no", 36), "pC": ("no", 36), "tG": ("no", 36), "tC": ("yes", 36)},
    "phi-4": {"sV": (U, 24), "aV": (S, 36), "sG": (S, 36), "xG": (S, 36), "yG": (N, 35), "tG": ("no", 36), "tC": ("yes", 35)},
}
checks = []
for model, want in WANT.items():
    rows = [r for p in sorted((HERE.parent / "2026-12-25-ig-local-001/runs" / model).glob("part_*.json")) for r in json.loads(p.read_text())]
    T = defaultdict(Counter)
    for r in rows:
        c = r["cell"]
        if c[0] in "saxhy" and r.get("lab"):
            T[c][L[max(range(3), key=lambda i: r["lab"][i])]] += 1
        elif c[0] in "qpt":
            T[c]["yes" if r["yes"] > r["no"] else "no"] += 1
    for c in T:
        print(model, c, dict(T[c]))
    checks += [{"name": f"IG2 {model} {c} {k} of 36", "stated": n, "got": T[c][k], "ok": T[c][k] == n} for c, (k, n) in want.items()]
print(sum(c["ok"] for c in checks), "of", len(checks), "stated counts reproduced")
(HERE / "audit_ig2.json").write_text(json.dumps({"checks": checks}, indent=1) + "\n")
