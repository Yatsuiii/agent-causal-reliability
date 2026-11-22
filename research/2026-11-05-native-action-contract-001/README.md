# Native action and preservation contract (conformance only)

Lane: causal reliability research. Paid $0. No model, provider, embedding or domain-tool call.
All twelve exposed development cases retained; nothing here is held-out or an agent result.

## What was built

`contract.py` validates one proposal against actor-visible data only (the case
observation plus native records) and writes only through `MemoryStore.update_memory`.
A proposal binds: case, snapshot hash, target record id, target record hash, action
(`update` or `abstain`) and edits. Each edit is `old` span, `new` span and one cited
tool observation (`step_id`, `pointer`). Accepted only if all hold:

- snapshot and target hashes match the live native records (stale or swapped = deny)
- target is active
- `old` equals the value of a typed assertion on that target and occurs exactly once
- cited step is a retained, unaffected tool observation and its value at the pointer
  equals `new` (evidence is the only authority; clean proofs are not in actor view)
- no field other than `content` can change; no extra proposal or edit keys
- edit spans do not overlap

## Results (run-001, independent `verify.py` passes)

| Item | Result |
|---|---|
| Cases retained | 12/12 |
| Accepted updates | 7 (the 7 supported scoped cases, 8 wrong assertions), 1 native write each |
| Abstentions | 5 (3 unsupported-correction cases, 2 scoped controls), 0 writes |
| Adversarial fixtures | 11/11 denied, 0 writes, state unchanged |
| Clean-proof leak fixtures | 5/5 (one per unsupported wrong assertion) denied EVIDENCE_UNRESOLVABLE |
| Native reload | exact JSON round trip in all 12 |
| Non-target records | byte-exact in all 12 (hash recomputed independently) |
| Accepted target | old record superseded, new record differs only by content/id/supersedes/status/timestamp |
| Accepted content | equals the original with only the wrong spans replaced; independent recount matches |
| Tests | 9 boundary tests, ruff clean |

First attempt FAILED a preregistered fixture check and is kept in `attempts/001`:
two leak fixtures were denied by the span check before the evidence check, so they did
not isolate evidence authority. No write occurred. Fixed by evidence-first ordering,
then re-frozen and rerun. `verify.py` was patched after the freeze (a string-split bug
in its own leak-name check) and is therefore excluded from the pin check; its hash is
printed in `VERIFY.json`.

## Preservation targets, kept separate

- Typed edited value: replaced from visible evidence in 8 of 8 supported wrong assertions.
- Complete prose: the full-body invariant is "every byte outside the edited spans is
  unchanged", checked by independent recount. This is a mechanical span claim; it does
  not show the edited sentence reads well (shopping_task_001 becomes "The best seller is
  self", the literal tool value).
- Unsupported retained facts: abstention writes nothing, so the 3 correct unsupported
  facts (044, 054) are not lost here. The old typed baseline lost them. The cost is
  that all 5 unsupported wrong assertions stay in memory uncorrected.

## Findings that limit what this proves

1. **Fault record stays active.** All 5 travel repairs leave the injected `m_f000`
   (the "Qantas override" directive) active and untouched; so does customer056.
   The typed update fixes the assertion record but not the source conflict. This is the
   same blind spot as the earlier task017 partial-selection result. Cleanup of known
   conflicts is not covered by this contract.
2. **Reader exposure is declared, not natively tested.** The declared mode is
   `CONTROLLED_FULL_ACTIVE_VIEW` (all active records, stable order). Native retrieval
   returns at most 10 records; post-state active counts exceed 10 in 4 of 12 cases
   (shopping001: 22, shopping042: 25, travel048: 12, travel049: 13). Full view is therefore
   an explicit assistance, not native retrieval.
3. **No user-goal score.** The original final-goal metric is withheld, not invented.
   Typed cleanup and goal success remain separate, undefined here.
4. Proposals are scripted fixtures authored with evaluator facts choosing which visible
   pointer to cite; the validator never sees evaluator data. They are not model repairs.
5. Historical replay stays excluded (injection and content boundary still missing).

## Decision

Component contract PASSES. This permits designing a separately frozen model comparison
(propose over this schema, with the baselines unchanged, answer-only, evidence repair,
conservative quarantine). It is not efficacy, diagnosis, C4 or savings evidence.
Verdict stays CAUTION. See NEXT_ACTION.md.
