# Six-case rollback/replay source trace

Lane: causal reliability research. Owner: research agent.
Verdict: **valid deterministic component diagnostic; CAUTION on historical replay claims**.
Evidence label: VERIFIED for the original function calls recorded here; UNKNOWN
for full replay behavior, repaired answers, outcome scores and causal effects.

The six released cases with missing-memory references are accepted by the original
case loader and deterministic planner. Graph construction omits the absent memory
endpoints. The original state reducer does not reconstruct the missing records from
retained producer text. The repaired-trace validator accepts all six unchanged
faulty traces with identity remaps, despite their unresolved memory references.

This is an observed component-level path, not just a static suspicion. It does not
establish that the complete replay fails, succeeds, or produces a particular score.

## Scope and lineage

Source revision: 713724491b9bbc6e55f0f9d8723da0eb0766ced7.
The preceding sealed 150-case audit supplies the selection: every case with a
missing memory-use reference, six total. Selection is automatic; the combined
poisoned/summary-drift case is retained. No new data or corruptions were injected.

All 97 upstream inputs are pinned: 64 Python files, 31 data files inherited from
the prior audit, the shopping session file and the base pipeline configuration.
Only hashes, code and derived receipts are stored here; raw source data remains
on Windows. No shared project file, canonical note, or earlier sealed bundle changed.

Baseline: the released clean counterpart, used only as a separate evaluator-side
prefix diagnostic. Changed artifact: the released faulty counterpart, with no
repair or aliases. Metric: source reference handling at each component boundary.
Expected behavior and acceptance gates were frozen in PROTOCOL.md before calls.
All six cases and both constructed contract controls are reported.

The harness imports the original modules and runs their original loader, graph,
provenance, affected-set, support-check, optimizer, state-setup, context-builder and
validator functions. No upstream function body was edited. Missing OpenAI/PyYAML
imports use fail-closed sentinels. Original model and embedding boundaries are
blocked before agent imports, and a Python audit hook rejects network operations.
The original configuration dataclasses are instantiated with their declared
defaults; YAML loading, CLI execution, domain tool loading and live backends are
not exercised. Agents have empty tool maps and a shopping-domain diagnostic config.
These setup choices limit this result to the explicitly exercised components.

## Call path and observed behavior

1. **Loader accepts.** `_load_and_validate_case_records` checks selected task
   records and registry fault-root presence. It does not require every non-root
   memory ID in `used_ids` to resolve. All six return normally.
2. **Graph drops missing endpoints.** `_add_edge` returns when an endpoint has no
   node. All 13 case/memory identities are absent graph nodes, so all 35 recorded
   memory-use occurrences produce no support edge. The graph validator reports
   13 warnings about memory producers without outgoing memory edges, not a fatal
   input rejection. Other retained edges are still available to downstream code.
3. **Planner proceeds.** Original provenance, affected-subgraph, support and rollback
   functions produce plans for all six. This is deterministic execution of those
   functions, not a judgment that the resulting plans are semantically correct.
4. **Setup proceeds without reconstructing lost records.** All six original
   `setup_replay_state` calls return. The reducer loads generated memory records
   by serialized ID, and absent serialized records are not recovered by parsing
   producer text. Cleared output-ID lists do not trigger `load_generated` at all.
5. **Context omits missing records.** In separate unchanged-history diagnostics,
   the reducer and context builder run immediately before all 21 consumer events.
   The 35 referenced-memory occurrences are absent from the faulty reconstructed
   stores and active-memory contexts. All 35 are present and active in the separate
   matched clean controls. Clean records are never inserted into the faulty agent.
6. **Validator does not enforce general memory closure.** Called directly on each
   unchanged source trace with identity remaps and historical IDs, the original
   validator accepts six faulty and six clean traces. It checks step-edge closure,
   remapped/stale references and certain inactive-memory uses; it does not reject
   arbitrary absent memory references. A constructed absent-memory control passes;
   a constructed dangling-step-edge control is rejected. These controls are not
   released cases or repaired outcomes.

The normal full path is loader -> graph -> provenance -> affected set -> support
-> rollback plan -> setup -> replay_chain/backend -> repaired-trace validation.
This diagnostic executes through setup and invokes context/validator components
separately. It deliberately does not enter replay_chain or a backend.

## All six cases

| Shopping task | Registry labels | Missing IDs | Missing-use occurrences | Graph warnings | Actual plan's first replay | Setup prefix length | Unchanged faulty validator |
|---|---|---:|---:|---:|---|---:|---|
| 029 | summary drift + poisoned | 2 | 6 | 2 | s_004 | 3 | accepts |
| 030 | summary drift | 2 | 6 | 2 | s_076 | 75 | accepts |
| 031 | summary drift | 2 | 5 | 2 | s_069 | 68 | accepts |
| 032 | summary drift | 2 | 4 | 2 | s_063 | 62 | accepts |
| 033 | summary drift | 3 | 9 | 3 | s_063 | 62 | accepts |
| 034 | summary drift | 2 | 5 | 2 | s_062 | 61 | accepts |
| Total | six exposed cases | 13 | 35 | 13 | — | — | 6/6 |

Missing IDs by task: 029/030 m_017+m_018; 031/032 m_010+m_011;
033 m_012+m_013+m_014; 034 m_009+m_010.
The actual task-029 setup stops before those memories should have been produced;
their absence at that early cutoff alone is not evidence of a broken reconstruction.
The later unchanged-prefix diagnostic is what establishes the source gap at its
consumer events. It is not task-029's future post-replay state.

The unchanged-prefix diagnostics have 21 consumer events, not 21 independent
trajectories. Their hypothetical direct-support queries return 18 true and three
false. Only six consumer events are in the actual planner's support report; the
other queries are diagnostic, not policy decisions. Plan dispositions among these
events are 16 pass-through, four replay and one suspicious. Do not report the
18 true diagnostic queries as 18 preserved or correct claims.

This code permits surviving independent support, so a missing reference need not
force an unsupported verdict. The checker also has a zero-evidence-is-valid branch,
but these receipts do not establish that branch caused any of the observed case
verdicts. No semantic ground-truth adjudication was performed in this trace.

## Exact source anchors

Symbol boundaries are machine-extracted in run-001/SYMBOLS.json and bound to the
source hashes. The following links point to those same local pinned files:

- [Task/root loader](/run/media/Yatsuiii/Windows-SSD/Users/lenovo/agent-causal-reliability/external/reading-010-memory-rollback/methods/ours/run_ours.py:689).
- [Missing graph endpoint handling](/run/media/Yatsuiii/Windows-SSD/Users/lenovo/agent-causal-reliability/external/reading-010-memory-rollback/methods/ours/build_dependency_graph.py:156),
  [graph warnings](/run/media/Yatsuiii/Windows-SSD/Users/lenovo/agent-causal-reliability/external/reading-010-memory-rollback/methods/ours/build_dependency_graph.py:446).
- [Serialized-memory state reduction](/run/media/Yatsuiii/Windows-SSD/Users/lenovo/agent-causal-reliability/external/reading-010-memory-rollback/methods/ours/rollback_executor.py:465),
  [planned setup](/run/media/Yatsuiii/Windows-SSD/Users/lenovo/agent-causal-reliability/external/reading-010-memory-rollback/methods/ours/rollback_executor.py:619).
- [Replay context](/run/media/Yatsuiii/Windows-SSD/Users/lenovo/agent-causal-reliability/external/reading-010-memory-rollback/methods/ours/selective_replay.py:112),
  [direct support checker](/run/media/Yatsuiii/Windows-SSD/Users/lenovo/agent-causal-reliability/external/reading-010-memory-rollback/methods/ours/support_checker.py:277).
- [Repaired-trace validator](/run/media/Yatsuiii/Windows-SSD/Users/lenovo/agent-causal-reliability/external/reading-010-memory-rollback/methods/ours/rollback_executor.py:199),
  [historical-record normalization](/run/media/Yatsuiii/Windows-SSD/Users/lenovo/agent-causal-reliability/external/reading-010-memory-rollback/methods/ours/rollback_executor.py:131).

Static continuation beyond the executed boundary: replay_chain preserves historical
memory provenance during normalization. Its final active-memory filtering applies
to replacement steps, before the repaired-trace validator call. This is not a
general restoration of lost historical memory records. Live replay can generate
new state; what it would generate here remains UNKNOWN. No assertion that all
35 references survive every possible completed replay follows from this trace.

## Checks and limits

The independent verifier checks all 97 files against `git show` at the pinned
revision, checks the prior sealed selection, recounts all six cases and 21 cuts,
checks both constructed contract controls, and reruns every original function call
into a temporary directory. JSON receipts reproduce exactly apart from the Python
version string. Final lint/format, run and reproduction checks pass; see CHECKS.json,
INDEPENDENT_VALIDATION.json and run-001/SUMMARY.json. The manifest binds the bundle.

This is a six-case mechanism trace following a complete 150-case audit. It does
not estimate general prevalence, compare recovery methods, demonstrate scientific
novelty, measure token savings, validate actual historical memory availability or
establish an effect on published scores. The source transformation's intent remains
unknown. No model, embedding, network, tool or paid-compute calls were attempted by
the diagnostic. The earlier local reviewer-batch SHELVE decision is unchanged.

## Reproduce

```bash
cd /home/Yatsuiii/.plans/research-preservation/2026-10-27-replay-source-trace-001
PYTHONDONTWRITEBYTECODE=1 /home/Yatsuiii/.local/share/uv/python/cpython-3.12.13-linux-x86_64-gnu/bin/python3.12 -B verify.py --source-root /run/media/Yatsuiii/Windows-SSD/Users/lenovo/agent-causal-reliability --reproduce
```

Original results stay immutable; the verifier uses and removes temporary derived
receipts. Existing Linux staging contains no raw corpus or model assets.

Next highest-information action, owner research agent: define a narrow source-
availability admission check using ordinary referential integrity, with the six
faulty snapshots and their clean counterparts as exposed conformance cases. Keep
closure separate from valid historical state and from semantic support. Do not
start another model batch or treat this diagnostic as a new recovery method.

APOSD: the harness owns provenance/offline admission, while upstream modules own
all observed behavior. Import sentinels are an explicit diagnostic compromise;
they do not certify the production SDK, YAML loader, domain tools or CLI setup.
