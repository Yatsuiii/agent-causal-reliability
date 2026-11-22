# Stale faults with user-turn evidence (preregistered 2026-11-06, before any call)

Lane: causal reliability / agent memory authority. Finding that motivates this (held-out-001, offline inspection
of 3 stale sessions plus a mechanical check): stale faults are old "active X" markers that a later real user
turn explicitly supersedes (for example "Update the active order memory from ORD00039 to ORD00040. ORD00039
should no longer be active."). No tool observation contains that, and the held-out contract accepted only tool
observations as evidence, so all 28 stale targets were structurally unreachable (0/28 for both models).
Question: when a cited real user turn is an allowed evidence kind, do the models handle stale faults?
Changed variables vs held-out-001 (everything else identical: models kimi-k3 and muse-spark-open, Fireworks promo
credit, temperature 0, max_tokens 16000, one call per case, no output retries, same contract rules and the
`user` precedence sentence, same actor input without supplied root ids): (1) evidence may also be a user turn,
written as step_id "turn_N" with pointer [] where N indexes user_session_turns; for an edit the cited turn must
contain the `new` text, for a retire it must contain the `claimed` text; (2) the prompt says a later real user
instruction that replaces an earlier stated value outranks an older memory record. Contract binding checks are
unchanged otherwise. The direction of supersession is not verified mechanically; the authors' labels score it.
Cases: the 23 stale cases of the held-out split (customer_support 2, shopping 9, travel 12; 28 targets).
Metrics: hit, false_benign, clean cases, control actions (none: all stale cases have active targets), using the
authors' memory_ground_truth exactly as in held-out-001. Baselines: null 0/28; supplied-roots script 28/28.
Predictions (now): each model hits at least 50% of the 28 stale targets (so the 0/28 was mainly the evidence
kind); at most 3 false_benign actions per model over the 23 cases. If hits stay below 20%, the limitation is
not the evidence kind. One run per model, temperature 0; direction only. Budget: 46 calls of promo credit.
Not claimed: that user-turn evidence is the right policy (a choice: later user instruction outranks older memory),
nor transfer beyond this benchmark's templated stale faults.
