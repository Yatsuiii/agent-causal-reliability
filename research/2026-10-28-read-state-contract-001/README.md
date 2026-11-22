# Memory-read state contracts differ in12/40 cases

Lane: causal reliability research. New phase-aware read-visibility checker and a
paired native retrieval control; no new model responses or repair writes.

| Group | Cases | Read IDs visible under prefix | Visible under supplied snapshot | Cases with requested-state disagreement |
| --- | --- | --- | --- | --- |
| poisoned |16 |16 |15 |1 |
| stale |10 |0 |10 |10 |
| summary_drift |14 |14 |13 |1 |
| Total |40 |30 |38 |12 |

Three supplied snapshots contain records produced at/after the selected read:
tasks008,009,033. Snapshot consistency is not historical availability. The two
snapshot-incompatible read cases are009/033; all10 stale reads are incompatible
with recorded-prefix lifecycle but compatible with supplied snapshot statuses.
These are **ID-visibility results**, not agent failures or historical-replay scores.

Task019 explains the distinction: m_f002 is produced at s_008 and deleted at s_013,
yet requested by s_035. The supplied memory row instead marks it active with author
injected_fault_script. Its activation timing is not encoded by that marker. The
same pinned native MemoryStore retrieval method on the same final query returns
4 active IDs under the prefix-initialized store, excluding m_f002, and5 under the
provided snapshot, including it. Only the second ID set matches the recorded read.
No original embedding ranking, agent reasoning or historical outcome was reproduced.

The pure check_read API requires state_mode explicitly. TRACE_PREFIX tracks
production/retirement; unproduced initial records are UNASSESSED. PROVIDED_SNAPSHOT
uses supplied statuses and reports later-produced IDs. Only memory_read is checked;
historical claim/final_answer citations are NOT_APPLICABLE, preserving the earlier
global reference-closure contract. Missing/inactive/unknown IDs stay distinct.
Even READ_IDS_VISIBLE leaves full historical replay UNASSESSED.

SOURCE_PATHS.md traces actual native callers: prefix reduction, fresh-memory probes,
and faulty-session replay with a seeded injection-boundary package. They use
different state semantics. We have not verified an injection-time package for all
40 flat controlled packets. Do not choose a mode based on which produces a pass,
or reclassify snapshot-level/fresh-turn evidence as historical reproduction.

Checks:5 fixture tests cover snapshot reactivation, retired historical citations,
future records, unknown initial records and explicit mode/unique-ID validation.
All40 comparisons are retained. Independent verify.py reconstructs state tables,
SQL-recounts groups, checks170 pins and source-AST-derived native store hashes/ID
sets. It runs no native retrieval, model or embedding operations. Ruff passes.

Native cost:2 MemoryStore instances/loads and2 retrieval-method calls. Two local
raising embedding stubs trigger the documented recency fallback; provider embedding
calls0, model/vocabulary/tool calls0, native repair updates0, paid$0. All active
records fit limit10, so inclusion does not depend on ranking. Raw stores/queries
stay RAM/Windows; only ID/status/count/hash receipts are persisted.

```bash
PYTHONDONTWRITEBYTECODE=1 /home/Yatsuiii/.local/share/uv/python/cpython-3.12.13-linux-x86_64-gnu/bin/python3.12 -B verify.py
```

The preceding admitted task003 study remains valid within its narrow scope; its
read IDs are visible in both views. Its model answers equal deterministic extraction,
and ordinary reconciliation without faulty-root IDs selects the same correction.
The old task002 failed trial/reviewer-batch SHELVE remain unchanged. No semantic
precision, novel diagnosis method, generalized recovery, C4 or savings claim.

Artifact claim is consumed. MANIFEST.json and sibling ZIP/SHA256 preserve the
bundle. Prior artifacts/project data were not edited; canonical Windows project/
vault/graph integration remains pending. APOSD/DDIA: one pure visibility boundary,
explicit state contract, exclusive immutable experiment outputs; no state blending
or new persistence architecture.

Decision: require declared state semantics before further recovery evaluation.
Fresh-memory snapshot experiments are possible under their explicit contract;
historical replay stays unadmitted without an independently verified injection
boundary and content/history contract. Fix ordinary parser/schema coverage before
interpreting its abstentions as a need for a complex causal method.
