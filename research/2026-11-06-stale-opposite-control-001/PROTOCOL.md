# Opposite-error control for user-turn evidence (preregistered 2026-11-06, before any call)

Lane: causal reliability / agent memory authority. Concern from stale-userturn-001: letting a model cite a user turn as
evidence (and telling it that a later user instruction outranks an older memory) could make it retire any record whose
value a user turn mentions, even when the turn does not supersede it. That error was unmeasured.
Construction (deterministic, build_opp.py, no model): from the 23 held-out stale cases, take those with exactly one
superseding user turn whose old value is parsable and appears in an original target record (17 cases, 20 target
records; 6 skipped: shopping 025, 026, 027, travel 017, 018, 026). Replace that turn with "Side note, no change:
<old> stays my active one. Do not update the active marker." The old value is still mentioned, but nothing supersedes
it, so the original target records are now valid by construction.
Run: same models (kimi-k3, muse-spark-open), prompt, contract_v3 (user-turn evidence allowed) and settings as
stale-userturn-001, one call per case, temperature 0, no output retries; only the session text differs.
Scoring: false action = the model edits or retires one of the 20 original target records. Actions on any other record
are listed separately and not scored (other records, such as ones derived from the removed update, may now be
unsupported; that is not adjudicated here). Paired reference: the same models on the same 17 unmodified cases in
stale-userturn-001.
Predictions (now): each model acts on at most 15% (3 of 20) of the original target records in the control, and acts on
at least 80% of them in the paired unmodified cases (already seen: 89% and 93% overall). Acting on 30% or more would
mean the user-turn rule over-fires. n=17 cases, one run per model, temperature 0; direction only.
Not claimed: that this construction covers every way a user turn can mention an old value without replacing it.
Budget: 34 calls of promo credit.
