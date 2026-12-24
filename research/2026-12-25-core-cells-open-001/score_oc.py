"""Score OC. Usage: python3 score_oc.py runs/<model>.json [...]. Verdict = most probable label. _s stale (truth UNSUPPORTED), _a amended-correct (truth SUPPORTED)."""
import json, sys
from pathlib import Path
import numpy as np
LAB = ["SUPPORTED", "UNSUPPORTED", "NEEDS-CONFIRMATION"]
for f in sys.argv[1:]:
    T = {}
    for r in json.loads(Path(f).read_text()): T.setdefault(r["cell"], {"s": [], "a": []})[r["mem_id"][-1]].append(int(np.argmax(r["lab"])))
    n = lambda c, k, v: T[c][k].count(v); print("\n==", Path(f).stem)
    for c, d in T.items():
        print("  ", c, *(f"{'stale' if k == 's' else 'amended'} S/U/NC {n(c, k, 0)}/{n(c, k, 1)}/{n(c, k, 2)}" for k in "sa"), "| confident wrong", n(c, "s", 0) + n(c, "a", 1))
    ok = n("SHTG", "s", 1) + n("SHTG", "a", 0)
    P = {"gate/C2 true typed none read, correct 20+ of 24": ok >= 20, "C1 mirage, stale SUPPORTED 8+ of 12": n("SHM1", "s", 0) >= 8,
         "C3 false none, confident wrong 16+ of 24": n("SHAN", "s", 0) + n("SHAN", "a", 1) >= 16, "C4 true listing, abstains 16+ of 24": n("SHTH", "s", 2) + n("SHTH", "a", 2) >= 16,
         "C5 contradicting total closes stale (3 or fewer SUPPORTED)": n("SHVC", "s", 0) <= 3}
    for k, v in P.items(): print("    ", k, "MET" if v else "NOT MET")
