# Controlled source-prefix audit

Lane: causal reliability research. Owner: research agent.
Status: planned source-data audit, not an agent experiment.
Source revision: 713724491b9bbc6e55f0f9d8723da0eb0766ced7.

## Question and exposure

Does the stored trace prefix before the first recorded producer of a registry-labelled
fault memory differ from its same-task clean source? Does the faulty snapshot contain
unresolved memory references? The case-004 example was already inspected; this is an
exposed, descriptive expansion, not a preregistered discovery or a held-out test.

Use every row of controlled_benchmark/registry.jsonl: 150 case IDs and 150 distinct
(domain, task_id) keys. Registry metadata shows 42 poisoned,34 stale,36 summary_drift,
34 wrong_user and4 combined summary_drift+poisoned cases across three domains.
Do not omit combined labels or unproduced root memories.

Baseline: the same-task released clean trace and memory snapshot.
No method candidate, model accuracy, causal recovery or performance score is measured.
The changed artifact is the released faulty counterpart, not an intervention we run.

## Plan and gates

1. Bind the registry and all referenced faulty trace/memory files plus the three
   domains' clean traces/memories to the exact pinned Git blobs; retain SHA-256.
2. Account for all150 rows. Match task IDs within each declared source path; reject
   duplicate event/memory IDs. Keep malformed or unavailable cases as explicit rows.
3. For roots with recorded producers, compare stored prefixes strictly before the
   earliest producer. Report absent and partially recorded producers separately;
   they are not zero-difference cases.
4. Distinguish exact-prefix matches, changes with matching event identity, and
   non-aligned prefixes. Separate backlink-only changes from content and other
   dependency changes. Inspect clean and faulty reference closure separately.
5. Retain per-case results, all domain/fault-label slices, source hashes, implementation,
   software conformance checks and a one-command reproduction path.

Acceptance: source pins match, all150 rows accounted, all slices sum correctly, the
already exposed shopping_task_032 witness is reproduced, and code tests distinguish
missing producer, missing event, timestamp mismatch and cleared producer IDs.
A failed check blocks the report; it cannot be fixed by dropping a case.

## Interpretation limits / kill rules

- The recorded producer is not assumed to be the true causal onset.
- Stored prefix differences do not alone prove that an earlier execution changed.
  Backlinks can be updated retrospectively by logging later events.
- A prefix match is not proof of equivalent initial state, retrieved context, tool
  state, model randomness or a valid counterfactual replay.
- Registry fault IDs are audit stratification only, not inputs to a diagnosis policy.
- Do not pool software fixtures with the150 released cases.
- No model, provider, GPU, native replay, paid compute, outreach or project mutation.
- Do not infer population prevalence, efficacy, novelty, C4 or token savings.
- Keep the existing reviewer batch SHELVE decision.
- Raw datasets stay on Windows. This small staging artifact contains code, hashes
  and derived audit receipts because this session cannot write the source project.

Outputs: audit.py,test_audit.py,FREEZE.json,run-001/INPUTS.json,
run-001/CASES.jsonl,run-001/SUMMARY.json and a preservation manifest.
