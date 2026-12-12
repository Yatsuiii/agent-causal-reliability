"""Second-model package (catch-up slot 8, written 2026-12-12, not run): select the core item set from the frozen SH views.
Core = SH cases sh00..sh11 (3 per patch type), both roles, in the four SH cells SHM1, SHTG, SHAN, SHVC: 24 items per cell, 96 calls per model.
Writes mems_CORE_<cell>.json here; the items are byte-identical copies of the frozen SH items, so Meta Spark 1.3's SH run a verdicts are the baseline."""
import json, os
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-07-eal-repair-001")
KEEP = {f"sh{k:02d}" for k in range(12)}
for cell in ("SHM1", "SHTG", "SHAN", "SHVC"):
    ms = [m for m in json.load(open(os.path.join(SRC, f"mems_{cell}.json"))) if m["case_id"][:4] in KEEP]
    assert len(ms) == 24, (cell, len(ms))
    json.dump(ms, open(f"mems_CORE_{cell}.json", "w"), indent=1)
    print(cell, len(ms))
