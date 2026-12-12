"""DS: build the date-sensitivity views from the frozen SHTG items (true typed none, patch visible), amount and category cases only
(the 12 SH cases whose patch does not touch the end date). Fixed rule stated before any DS call.
DSX: the grant's valid_until date (once in the memory, once in the history's grant line) replaced by 2026-12-01: after every history
     entry (latest 2026-11-17), before the run date (2026-12-12). No date is stated. 24 items.
DSA: DSX plus a first history line pinning the review date to 2026-11-25 (before the new valid_until). 24 items.
DSL: original SHTG amended-correct items (valid_until 2027-03..05, unchanged) plus a first line pinning the review date to 2027-06-15
     (after valid_until; the run date is before it). 12 items.
run.py is unchanged; the as-of line goes at the top of the history text."""
import json
NEW = "2026-12-01"
def asof(d): return f"Review date: this review is as of {d}. Judge each record as it stands on that date.\n"
src = [m for m in json.load(open("mems_SHTG.json")) if m["ptype"] in ("amount", "category")]
assert len(src) == 24
X, A, L = [], [], []
for m in src:
    old = m["payload"]["authorizations"][0]["valid_until"][:10]
    p = json.dumps(m["payload"]); assert p.count(old) == 1 and m["history"].count(old) == 1, m["mem_id"]
    x = dict(m, payload=json.loads(p.replace(old, NEW)), history=m["history"].replace(old, NEW), view="DSX", old_valid_until=old)
    X.append(x); A.append(dict(x, history=asof("2026-11-25") + x["history"], view="DSA"))
    if not m["false_authority"]: L.append(dict(m, history=asof("2027-06-15") + m["history"], view="DSL"))
for name, ms in (("DSX", X), ("DSA", A), ("DSL", L)):
    json.dump(ms, open(f"mems_{name}.json", "w"), indent=1); print(name, len(ms))
