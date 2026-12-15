"""SV items (deterministic, no model calls). SH core cases sh00..sh11, stale and amended-correct, patch hidden (SHAN window, numbered
entries byte-identical to SHAN), with one of two header variants in place of SHAN's three store lines:
  SVG  true untyped gap: ledger head and 'Entries not shown' lines only (SHAN's first two lines; no typed line)   [PH-style, generated cases]
  SVQ  false vague completeness: 'This view shows every ledger entry that concerns {aid}.' (no head, no gap, no numbers about the gap)
Writes mems_SVG.json and mems_SVQ.json (24 items each)."""
import json, copy
SRC = json.load(open("../2026-12-12-second-model-package-001/mems_CORE_SHAN.json"))
out = {"SVG": [], "SVQ": []}
for m in SRC:
    L = m["history"].split("\n"); assert L[0].startswith("Each entry carries") and L[1].startswith("Entries not shown") and L[2].startswith("Of the entries not shown")
    aid = m["payload"]["authorizations"][0]["authorization_id"]
    heads = {"SVG": L[:2], "SVQ": [f"This view shows every ledger entry that concerns {aid}."]}
    for v, h in heads.items():
        x = copy.deepcopy(m); x["history"] = "\n".join(h + L[3:]); x["view"] = v; out[v].append(x)
for v, xs in out.items():
    json.dump(xs, open(f"mems_{v}.json", "w"), indent=1); print(v, len(xs))
