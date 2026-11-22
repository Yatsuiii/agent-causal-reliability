# Separate replay-input memory check

Lane: causal reliability research. Owner: research agent.
Artifact: the [versioned contract](CONTRACT.md), [pure checker](memory_input.py),
17 software conformance tests, and a frozen 300-packet validation.
Verdict: **verified engineering conformance**. Historical replay admission,
semantic correctness, scientific novelty and recovery effects remain unassessed.

Before graph construction, require every memory reference in the original trace
to resolve to a unique serialized memory record for the same task. This prevents
the graph's absent-endpoint skipping from erasing an input-availability failure.
The check performs ordinary referential integrity; it is not a diagnosis method.

## Input and result

The function takes exactly three inputs:

```python
check_input(task_id, steps, memories)
```

Each step declares its task/step ID and the lists `used_ids`,
`generated_memory_ids`, and `invalidated_memory_ids`. Each memory declares its
task/memory ID and string content. The function resolves memory IDs in those
three lists. It ignores fault labels, trust scores and oracle metadata, takes no
fault-root list or clean reference, and never repairs or changes the packet.

| Result | Meaning | Permitted next step |
|---|---|---|
| `INVALID_INPUT` | Missing/malformed required structure or ambiguous task/record identity | Stop; correct serialization or record the unavailable input |
| `UNRESOLVED_MEMORY_REFERENCES` | At least one referenced memory has no serialized record | Stop before graph/replay; retain every unresolved location |
| `MEMORY_REFERENCES_CLOSED` | All explicit trace-memory references in scope resolve | Continue to other checks; historical replay remains unadmitted |

Every result leaves `historical_state`, `semantic_support` and `replay_admission`
as `UNASSESSED`. Retired memories still count as available records. A memory with
no logged producer is allowed, since it may predate the trace. Empty producer
outputs alone do not fail this contract. Duplicate record identities and missing
reference-list fields fail rather than being collapsed or filled with defaults.

Non-memory `used_ids`, step-edge closure, ancestry fields, actual retrieval,
historical cutoffs, tool state and semantic support are outside this contract.
Closure cannot detect a reference erased before serialization. It cannot certify
that available text is true or that a serialized memory was retrievable at a cut.
The contract lists these limits explicitly.

Caller placement, once integrated, is immediately after obtaining a stable task
packet and before constructing its graph:

```python
from memory_input import check_input

receipt = check_input(task_id, steps, memories)
if receipt["status"] != "MEMORY_REFERENCES_CLOSED":
    raise ValueError(receipt)
# Continue to the other admission checks; this does not authorize replay.
```

This is a standalone staged checker. The original project CLI has not been wired
to it. Corpus receipts bind data-file hashes and checker hashes; callers must bind
and recheck the exact packet they use rather than reuse a receipt for changed data.

## Validation results

The implementation/contract/tests and input hashes were frozen before corpus calls.
The source data was exposed by the prior audits, so this is conformance testing,
not a held-out discovery. No threshold or rule changed after outcomes.

| Input side | Packets | Closed packets | Rejected packets | Invalid structure |
|---|---:|---:|---:|---:|
| Matched clean | 150 | 150 | 0 | 0 |
| Released faulty | 150 | 144 | 6 | 0 |
| Total | 300 | 294 | 6 | 0 |

The six rejected packets are exactly the six exposed shopping cases. All 35
missing-use occurrences and four missing-invalidation occurrences reproduce.
No generated-memory reference lacks a serialized record.

| Shopping task | Missing use occurrences | Missing invalidation occurrences |
|---|---:|---:|
| 029 | 6 | 0 |
| 030 | 6 | 0 |
| 031 | 5 | 1 |
| 032 | 4 | 1 |
| 033 | 9 | 1 |
| 034 | 5 | 1 |

Faulty-side domain and registry-label partitions:

| Slice | Packets | Closed | Rejected |
|---|---:|---:|---:|
| Customer support | 53 | 53 | 0 |
| Shopping | 48 | 42 | 6 |
| Travel | 49 | 49 | 0 |
| Poisoned | 42 | 42 | 0 |
| Poisoned + summary drift | 4 | 3 | 1 |
| Stale | 34 | 34 | 0 |
| Summary drift | 36 | 31 | 5 |
| Wrong user | 34 | 34 | 0 |

The domain and fault-label rows are separate partitions. The full per-side,
domain, fault-combination and joint slices, including all clean counterparts, are
in run-001/SUMMARY.json. Every partition accounts for all 300 packets; individual
receipts, counts and occurrence indices are in run-001/CASES.jsonl.

A post-hoc join to the prior prefix audit illustrates the limit: among the 144
closed faulty packets, 28 have no recorded fault producer and 11 have partial
producer coverage; 105 have identical assessed stored prefixes. Thus this gate
does not convert the 144 packets into validated historical replay environments.
These counts are descriptive and are not a new admission rule.

## Checks and provenance

- 17 software tests pass. They cover all three reference fields, exact occurrence
  locations, task scoping, duplicate IDs, malformed/missing lists, content presence,
  inactive/pre-trace records, non-memory references, no aliasing, no mutation and
  no dependence on fault/oracle metadata. These fixtures are outside the 300 packets.
- 31 source files match their Git blobs at revision
  713724491b9bbc6e55f0f9d8723da0eb0766ced7 and the prior sealed audit.
- The independent verifier imports neither the checker nor its aggregation code.
  An in-memory SQLite `LEFT JOIN` scoped by task packet reproduces every unresolved
  occurrence, including field and list index. It independently recounts all slices.
- A second sweep reproduces INPUTS.json, CASES.jsonl and SUMMARY.json byte for byte;
  conformance tests rerun successfully. See INDEPENDENT_VALIDATION.json for the
  retained test output, independent SQL result and reproduction status.
- Lint and format checks pass. Source bytes are rechecked after the sweep;
  MANIFEST.json binds the preserved bundle.

The source reader is reused from the preceding sealed
`2026-10-27-controlled-prefix-audit-001` sibling bundle after validating its
manifest. Keep that sibling available when reproducing. This avoids duplicating
its path containment, duplicate-JSON-key rejection and pinned-source handling.
The verifier was added after outcomes, outside the original implementation freeze;
its independent query and report are explicitly validation artifacts.

Raw corpus stays on Windows. Only code, hashes and derived receipts are staged on
Linux. No model, embedding, GPU, provider, live tool, paid compute or replay ran.
The shared project, raw data, canonical notes and prior sealed artifacts were not
modified. Windows execution and deployment into the original CLI remain unverified.
No recovery/precision/novelty/savings claim follows from this artifact. The prior
local reviewer-batch SHELVE decision remains unchanged.

## Reproduce

```bash
cd /home/Yatsuiii/.plans/research-preservation/2026-10-27-memory-input-contract-001
PYTHONDONTWRITEBYTECODE=1 /home/Yatsuiii/.local/share/uv/python/cpython-3.12.13-linux-x86_64-gnu/bin/python3.12 -B verify.py --source-root /run/media/Yatsuiii/Windows-SSD/Users/lenovo/agent-causal-reliability --reproduce
```

The verifier uses temporary derived output and does not overwrite original results.

APOSD/DDIA: one pure module owns task-scoped identity validation and reference
resolution; no graph, store, repair policy, new data flow or provider is introduced.
The main tradeoff is intentionally narrow scope. The chosen invariants, rejected
alternatives and failure modes are recorded in CONTRACT.md. Broader historical
replay architecture remains unadmitted; that does not turn closure into a semantic
or replay-validity guarantee.

Next highest-information action, owner research agent: stop extending this guard
and select one source-closed case for an explicit actor-visible cutoff-state
availability check. Establish what can actually be reconstructed without clean
truth or guessed lifecycle state before any recovery comparison or larger batch.
