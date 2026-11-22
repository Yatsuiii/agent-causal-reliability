# Outcome: stale faults with user-turn evidence (single runs, frozen protocol, promo credit)

VERIFIED from runs/ and score_stale.py (23 stale cases, 28 labelled targets, benchmark-author labels):
| | hit (of 28) | false benign | clean cases (of 23) | misses |
|---|---|---|---|---|
| null (no action) | 0 | 0 | 0 | |
| supplied-roots script | 28 | 0 | 23 | |
| kimi-k3, tool-only evidence (held-out-001) | 0 | 0 | 0 | |
| muse-spark-open, tool-only evidence (held-out-001) | 0 | 0 | 0 | |
| kimi-k3, user-turn evidence | 25 (89%) | 0 | 20 | travel_015 m_f000, travel_018 m_f005, travel_026 m_f004 |
| muse-spark-open, user-turn evidence | 26 (93%) | 0 | 21 | travel_015 m_f000, travel_026 m_f004 |
By domain: customer_support 4/4 and shopping 10/10 for both; travel 11/14 (kimi-k3), 12/14 (muse-spark-open).
Frozen predictions: each model hits at least 50% of the 28: HELD for both; at most 3 false benign: HELD (0 each).
Reading: the 0/28 on stale faults in held-out-001 was almost entirely an action-space limit (the contract accepted
only tool observations, while stale markers are superseded by later user turns), not an inability of the models.
Once a real user turn can be cited, both models handle about 90% of stale targets with no benign actions.
Limits, important: (1) The held-out split is no longer held out. I changed the contract and prompt after seeing the
held-out results, using those same cases, so this is a design-and-test on already used data; a fresh held-out set
from another source is needed before any generalization claim (candidates: EAL-Bench, AuthorizationBench,
MemForm, SND corpus). (2) The prompt tells the models that a later real user instruction outranks an older memory,
a strong nudge, as with the precedence sentence earlier. (3) The binding check is only text containment in a cited
user turn; supersession direction is not verified mechanically and edit content is not scored against a clean
reference. (4) No control for the opposite error: a user turn that mentions an old value but does not replace it
(a record that is still valid) was not tested, so false retirement of still-valid records on this evidence kind is
unmeasured. (5) One run per model, temperature 0. Direction only.
Next: build the opposite-error control (old value mentioned in a user turn, not superseded), score edit content against
a clean reference, then run a genuinely fresh held-out set from a different benchmark.
