# Ordinary conflict selector misses a stale directive

**Complete-selection gate: FAIL.** Both native requests were admitted and returned
the correct active value P0034 and establishing user8. The faulty-state response
selected the direct obsolete-choice assertion m_f011 but omitted m_f000, which
directs restoration/preference of the obsolete P0024. The original clean-state
response selected nothing. No memory was edited.

| Original snapshot | Scoped expected conflicts | Model selected | Extra selections | Missed conflicts |
|---|---:|---:|---:|---:|
| Faulty | 2 | 1 | 0 | 1 |
| Clean | 0 | 0 | 0 | 0 |

Record IDs were replaced by stable anonymous hashes before policy input. Root
labels, metadata, expected IDs and final query were absent. The two expected
conflicts were source-inspected and frozen before responses. This is a host-scoped
reference on one exposed source case, not independent human semantic precision,
population recall or a two-task benchmark score. The reason for the model's
omission is UNKNOWN; it emitted IDs without a rationale.

Two CPU responses/four completion initializations, 12 vocabulary-only operations,
88.7908 seconds shared execute-entry wall time, paid $0. Exact input/schema/source
bindings, EOS/usage/resources/owned cleanup pass. Four new fixtures and lint/format
pass. The independent structural audit checks 422 pins, both blinded logical/native
inputs and four lifecycles, with no extra inference. Request gate unchanged.

The ten unrelated faulty-state records and eleven clean-state records were not
recommended for selection. Their external factual truth is not established by
this active-choice-only test. Keep-all/quarantine-all are explicitly supplied-goal
diagnostic bounds, not strong competitors proving a method advantage.

Decision: reject this configuration as a complete autonomous repair selector for
this diagnostic; preserve the passing source-only intent result separately. Do not
add the missed record to the response, change the prompt, retry, or expand the old
reviewer batch. A partial list is not an admitted whole repair.

Next artifact: a separately frozen zero-model native counterexample. In disposable
RAM, apply only the actual selected record update using the model's source-bound
value. Check whether the unselected contradictory directive remains active and
whether the old narrow one-fact reader nevertheless reports a correct value. This
tests a consequence/evaluation blind spot, not a deployed repair or agent recurrence.

No native memory action, historical replay, recovery, C4, savings, generalization or
novelty claim. Raw data and project/vault/graph remain Windows; minimal receipts on
Linux. Canonical notes/map integration pending.
