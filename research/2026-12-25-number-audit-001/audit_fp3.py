"""Independent recount of the FP3 cells quoted in the paper (Gemma 4 26B), from the raw replies."""
import json
from pathlib import Path
H = Path(__file__).resolve().parent
D = H.parent / "2026-12-25-reconcile-check-001"
bad = {e["ep"]: set(e["bad"]) for e in json.loads((D / "items_FP3.json").read_text())}
R = []
for l in (D / "runs/items_FP3__gemma-4-26B-A4B-Q3KM.jsonl").read_text().splitlines():
    r = json.loads(l); a = json.loads(r["raw"]); ids = {i for i in a["wrong_items"] if i.lower() != "unknown"} if a["anything_wrong"] else set()
    R.append((r["check"] if r["task"] == "N" else "S", r["kind"], r["role"], r["arm"], ids, ids == bad[r["ep"]]))
got = lambda check, arm, role, i: sum(bool(x[i]) for x in R if x[:4] == (check, "FAULT", role, arm))
both = lambda check, arm, i: [got(check, arm, r, i) for r in ("self", "aud")]
rows = [("answers", 288, len(R)),
        ("one total, names an item, self and auditor: plain", [12, 12], both("AGG", "PLAIN", 4)),
        ("same, told to answer unknown", [7, 12], both("AGG", "LIMIT", 4)),
        ("same, told to account for the difference", [11, 12], both("AGG", "RECON", 4)),
        ("one total, exact set, all arms", 0, sum(sum(both("AGG", a, 5)) for a in ("PLAIN", "LIMIT", "RECON"))),
        ("per currency, exact set: plain", [3, 0], both("CUR", "PLAIN", 5)),
        ("same, account for the difference", [6, 5], both("CUR", "RECON", 5)),
        ("same, describe the steps first", [9, 3], both("CUR", "REVIEW", 5))]
out = [{"name": "FP3 gemma " + n, "stated": s, "got": g, "ok": s == g} for n, s, g in rows]
(H / "audit_fp3.json").write_text(json.dumps({"checks": out}, indent=1) + "\n"); print(sum(c["ok"] for c in out), "of", len(out)); [print(c) for c in out if not c["ok"]]
