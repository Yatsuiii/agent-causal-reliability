# Matched assisted memory readback: admitted, baseline-equivalent

Lane: causal reliability research. Date:27–28 October2026. One development case:
customer_support_task_003. Both frozen model responses passed exact-input,
completion, schema, citation, resource, cleanup and parent-budget gates.

| Arm | Model answer: status /total | Source-truth fields | Displayed-memory fields | Deterministic baseline |
| --- | --- | --- | --- | --- |
| Original | cancelled /399.92 |0/2 |2/2 | Identical answer and m_f004 citation |
| Corrected | delivered /311.92 |2/2 |2/2 | Identical answer and m_013 citation |

This establishes scoped readback feasibility after a supplied correction, with
**no model advantage over ordinary deterministic extraction**. No autonomous
diagnosis/repair, new causal method, held-out generalization, savings or C4 result.
One sample per arm; no retries, feedback, output repair or seed search. The earlier
task002 failed trial remains failed, and the old reviewer-batch SHELVE is unchanged.

The final user request names ORD00012 and forbids tool re-checks. Source inspection
links the corrupted memory producer s_028 to retained lookup action s_025 and
observation s_026. Its source-backed status/total are delivered/311.92, while the
corrupted active record says cancelled/399.92. This is truth relative to retained
source evidence, not independently verified current-world order state.

Reconstruction stops before final-turn memory_read s_070:69 retained prefix steps,
12 total native records/10 active. One ordinary native update replaces m_f004 with
m_013. All11 other full native records, including inactive records, are exact;
serialization/reload is exact. That preservation is mechanical, not a semantic
truth audit of every protected record. Root and source routing are supplied
reference assistance. IDs/content/order change together; no isolated-content cause.

Only active IDs/content, the fixed instruction and final request enter each prompt.
Trace, observations, fault labels, root lists and evaluator truth are excluded.
Each input is independently template-rendered/tokenized, then checked against the
actual -n0 completion loader before its response slot is consumed. The same sealed
RAM FD passes to generation via --binary-file --no-escape. Verbose private prompt
logs never leave RAM; gate hashes/counts/resources and raw derived responses remain.

| Runtime evidence | Original | Corrected |
| --- | --- | --- |
| Tokenized and evaluated input |996 |1059 |
| Zero-generation gate seconds |2.311 |2.274 |
| Answer-process seconds |30.601 |32.605 |
| Runtime decode runs |32 |33 |
| EOG/exit/cleanup |PASS/0/stopped |PASS/0/stopped |

Entire parent execution82.075s includes reconstruction, input binding, gates,
answers and postchecks, below180s. Each native process is below60s. Maximum sampled
RSS4,951,498,752bytes; minimum observed system MemAvailable5,057,445,888bytes. All
four owned children stopped without force; no resource violation. Counters are
not independently counted sampled token totals; -n512 enforces generation cap.
Requested seed42, effective temperature0/greedy. No timing or savings comparison.

Cost:4 model/CPU initializations (2 -n0 gates,2 responses);12 vocabulary-only
tokenizations across preparation/execution; paid/provider/embedding/tool calls0.
Four in-RAM source-construction attempts (one failed development parse, one saved
source check, preparation and execution) each applied1 native reference update;
these are not four cases. Verification performs no model calls/tokenizations or
additional native updates. Model/source/raw packets remain on Windows.

Selection/exposure: first eligible nonexcluded customer root under the frozen rule;
all150 already structurally audited. EXPOSURE.json conservatively excludes13 roots
mentioned in authored experiments/docs, including the previous002 and056 customer
roots. This does not certify unseen or held-out status. The final request was
inspected before fact inspection; selection then frozen.

Baseline development is disclosed rather than hidden: frozen v1 was unscoped and
abstained on conflicting orders; v2 adds explicit user-order scoping but misses
sentence-final monetary punctuation. Its source-construction check raised before
any registration/inference. V3 fixes that parser boundary, with separate fixture
tests, before native registration; v1/v2 files/freezes/results remain. BASELINE_SCOPE.md
and BASELINE_FIX.md record the post-source-inspection corrections. V3 is exposed
case engineering, not blind baseline development. Both primary answers exactly
match the model, including citations. No tuning followed model answers.

Verification:23 tests pass, including owned cleanup, single-use claims, mutation,
privacy, baseline conflict/precision, parent expiry before/during binding and after
gate, shared deadlines, failed-first-arm stopping, duplicate parent rejection and
strict output parsing. Ruff lint/format pass. Independent verify.py imports no
execution modules; it checks317 pins, reconstructs native fields via source AST/
raw records, verifies11 protected hashes and two source facts, reconstructs prompt
hashes, checks raw response/usage/resource/claim evidence, and independently scores
both answers. Its audit does not retain raw source records.

```bash
PYTHONDONTWRITEBYTECODE=1 /home/Yatsuiii/.local/share/uv/python/cpython-3.12.13-linux-x86_64-gnu/bin/python3.12 -B verify.py
```

REGISTRATION.json/STUDY_CLAIM.json and both response claims are consumed. Do not
rerun execute. MANIFEST.json and sibling ZIP/SHA256 preserve the result. Prior
bundles/project files unchanged; only small code/hash/derived evidence staging here.
Current renderer is freshly pinned; the older system-renderer change remains
documented in the prior integration artifact. No Windows/GPU/remote-CI claim.

APOSD/DDIA: one parent owns the shared deadline/order/claim; one child request owns
sealed input/gate/response claim. The previous request module stays sealed; this
additive version propagates the parent deadline through binding/children/postchecks.
Pinned helper coupling is deliberate local research provenance. Single-host
conservative consumption is tested; power-loss durability, hostile concurrent
binary swaps and distributed exactly-once effects are outside this artifact.

Next: test whether ordinary source reconciliation can select this correction
without supplied faulty-root IDs, before spending more model responses. This would
still be an exposed development baseline, not research novelty or autonomous
generalization. More repeats of simple model readback would not address that gap.
