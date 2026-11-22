# Retire arm C: find the root from evidence (preregistered 2026-11-06, before any call)

Lane: causal reliability research (year-long mission). Follows fault-flag-001
(flag lifts 8/12 -> 12/12). Question: with NO flag, can the same repairer, given a legal
retire action and an evidence rule, both repair and retire the injected root?
Model/settings identical to arms A and B: muse-spark-open, Fireworks promo credit,
temp 0, max_tokens 6000, one call per case, transport-timeout retry only, no output
retry or repair. Same 12 exposed development cases, same update contract (frozen).
Changed from A: prompt adds a `retire` list and a rule; no suspect ids are supplied.
Prompt disclosure: it tells the model that a retire action exists and may be used only
when a record asserts a value that a retained, unaffected tool observation contradicts.
Native action: MemoryStore.delete_memory. Contract2 (new file, frozen contract unchanged)
binding checks only: target active; `claimed` equals a typed assertion value and occurs in
the target text; cited step resolves (unaffected tool observation) to a value different
from `claimed`; target is not the update target. Semantic correctness is scored by the
evaluator, not the contract (as for updates).
Truth (evaluator-only, fixed now): retire set R = active faulty_memory_ids whose text
contains a wrong value that has visible support. R = {m_f000} in the 5 travel cases,
empty elsewhere (6 other injected records are already superseded in the snapshot;
customer056 is active but has no reviewed contradiction, a no-retire control).
Case pass = update part exact (as before) AND retired set (accepted deletes) == R.
Metrics: case passes /12; retire recall /5; false retires (any accepted delete outside
R, including correct flight records); update exactness; unparseable. No threshold
change after seeing results.
Pass bar: 12/12 and 0 false retires. Prediction (uncertain): update parts match arm B
where the root is retired first-class, but retire recall below 5/5 and at least one
false-retire risk on records sharing the claimed literal (e.g. other Qantas flights).
Falsified/failed otherwise reported as is. n=12, one model, one run: direction only.
Budget cap $2 promo credit.
