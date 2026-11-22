# Trace-memory input closure, version 1

Lane: causal reliability research. Owner: research agent.
Status: specified before implementation and corpus validation.
Contract ID: trace-memory-closure/1.

## Boundary

Run this check on a task's original serialized steps and memory records **before
graph construction**, because the released graph silently omits absent endpoints.
The checker accepts only `task_id`, `steps`, and `memories`. It takes no clean
counterpart, registry fault IDs, fault labels, ground truth, model or tool access.
Clean counterparts are separate evaluator-side conformance inputs.

This gate answers one question: do the explicit memory references in these trace
records resolve to unambiguous serialized memory records for the same task?
It does not certify the entire input, source truth, historical availability or replay.

## Rules

1. A task ID is a nonempty string. Both collections are lists of object records.
   Every record declares exactly that task ID. Step IDs are unique nonempty `s_`
   identifiers; memory IDs are unique nonempty `m_` identifiers within this packet.
   Identical IDs in different task packets are allowed. A memory record must have
   a string `content` field; empty strings are allowed and not interpreted.
2. Every step supplies `used_ids`, `generated_memory_ids` and
   `invalidated_memory_ids` as lists of nonempty strings. Missing, null or malformed
   lists are invalid input; they are never replaced with empty lists.
3. Check `m_` identifiers in `used_ids`, and every identifier in
   `generated_memory_ids` and `invalidated_memory_ids`, against this packet's
   memory IDs. The last two lists must contain only memory IDs. Preserve every
   occurrence and its step, field and list index in the result. Repeated references
   are not duplicate records and are not silently discarded.
4. All referenced memory records must resolve, regardless of active, superseded,
   deleted or quarantined status. Soft retirement retains source records. A record
   with no trace producer is allowed: it may predate the recorded trace. Neither
   absent producers nor empty producer outputs alone cause this gate to reject.
5. No guessing, ID aliasing, text extraction, oracle lookup, repair, graph creation
   or mutation is allowed. Non-memory `used_ids` entries are explicitly counted as
   unchecked by this contract. Step-edge/session closure and memory record ancestry
   (`derived_from`, `supersedes`, `last_modified_by`) belong to other checks and are
   not certified here. This scope is intentional, not a declaration that those
   fields are unimportant.

## Result

`INVALID_INPUT`: required identity/content/reference structure is malformed or
ambiguous. Return specific errors; do not report a closure result from a partial
or collapsed identity map. Reference totals are null in this status.

`UNRESOLVED_MEMORY_REFERENCES`: structure is checkable, but at least one memory
reference has no serialized record. Return every unresolved occurrence and its
location. This packet must stop before graph/replay admission.

`MEMORY_REFERENCES_CLOSED`: every explicit memory reference in scope resolves.
The packet may advance to further admission checks. **It is not admitted for
historical replay by this result.** Return `historical_state: UNASSESSED`,
`semantic_support: UNASSESSED`, and `replay_admission: UNASSESSED` for every result.

Receipts include the contract version, task ID, counts, errors and unresolved
locations, never source content. Data-file hashes and the checker/protocol hash
bind corpus receipts to exact source bytes in the harness. Recheck those bytes
before use; a receipt must not authorize a changed input. Direct API callers must
provide a stable packet and bind its identity at their own ingestion boundary.

## Verification plan and precommitted gates

This is exposed engineering conformance, not a held-out experiment. Baseline:
ordinary same-task membership/left-join checking; this implementation is that
baseline, not a new diagnosis method. The preceding source audit exposed six
faulty cases with 35 missing-use occurrences and four missing invalidations.

1. Meaningful tests must reject absent used/generated/invalidated memories,
   duplicate IDs, cross-task records, missing/wrongly typed reference fields and
   absent content; distinguish retirement/pre-trace records from missing records;
   preserve occurrence locations; verify no input mutation or dependence on fault/
   oracle metadata. Constructed fixtures stay outside the source denominator.
2. Freeze code, contract, protocol and all source input hashes before corpus calls.
3. Run all 150 registry task packets independently for each side: 150 faulty and
   150 matched clean packets. Labels and root IDs are evaluator stratification only.
   Keep every row and all domain/fault-combination slices, including new rejections.
4. All six known faulty packets must reject for unresolved references, reproducing
   all 35 missing-use occurrences and four invalidation occurrences. All 150 clean
   packets must have closed in-scope references. Other faulty results are reported
   without pre-assuming acceptance or relaxing this contract.
5. An independent simple membership loop must reproduce every missing occurrence
   and every aggregate; a separate run must reproduce receipts. Any failed gate
   blocks validation of this contract; no case dropping or post-result relaxation.

Budget: offline CPU only, no model, embedding, provider, tool, GPU or paid calls;
no shared project/data edits. Keep raw data on Windows and small derived receipts
in this authorized staging directory. The prior reviewer batch stays SHELVE.

## DDIA / APOSD review

Chosen design: a pure, versioned ingress check over existing serialized records.
One module owns identity/type checks and reference resolution. It introduces no
storage, event delivery or repair semantics. Task-scoped IDs prevent accidental
cross-task joins. Duplicate records reject rather than last-write-wins collapse.

Rejected alternatives: letting graph construction erase missing endpoints; filling
gaps from clean/evaluator-only data; rejecting every retired/pre-trace memory;
calling closure a historical snapshot or semantic-validity guarantee.

Failure modes: partial serialization, omitted fields, concurrent source edits,
stale receipts and overclaiming admission. Mitigations: required fields, explicit
failures, frozen byte hashes plus before/after source checks, and separate UNASSESSED
fields. Closure cannot detect a missing reference that was erased upstream or
reconstruct unlogged state. No historical replay architecture is certified.

Smallest proof artifact: this contract, pure checker, conformance tests, 300-row
source sweep and an independent reproduction receipt. A verified ingress guard
does not establish research novelty, usefulness, recovery quality or token savings.
