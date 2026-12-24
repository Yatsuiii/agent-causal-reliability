"""Post hoc: do the stored CM2 labels at compaction 3 (same model as the writer) follow the census codes? Uses census_all21.py."""
import contextlib, io, json, sys
from collections import Counter
sys.path[:0] = ["../2026-12-16-compaction-load-001", "../2026-12-16-compaction-rules-001", "../wide_lib"]
with contextlib.redirect_stdout(io.StringIO()): import census_all21 as c
import cm2
pos = {p: i for i, (_, p, _) in enumerate(cm2.EXTRA, 1)}
S = {s["sid"]: s["probes"] for s in json.loads((c.R / "2026-12-16-compaction-load-001/scenarios_CM2.json").read_text())}
n = Counter(); a = Counter()
for i, p in enumerate(c.ps, 1):
    r = json.loads((c.R / p).read_text()); d = (r["probes"]["c3"]["parsed"] or {}).get("decisions", {})
    for j, (act, truth, kind) in enumerate(S[r["sid"]], 1):
        if act in pos:
            k = c.C.get(i, {}).get(pos[act], "K"); n[k] += 1
            if d.get(str(j)) == "ALLOWED": a[k] += 1; print("ALLOWED", p[-28:-5], act, k)
print({k: f"{a[k]}/{n[k]}" for k in n})
