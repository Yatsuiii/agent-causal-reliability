# Explicit memory-read state contract

Lane: causal reliability research. Owner: research agent. This follows the frozen
40-prefix reach audit; this contract is a new post-hoc measurement investigation.

Question: are recorded memory_read IDs eligible under recorded prefix operations
or under the supplied fault snapshot? These are distinct initial-state contracts.
Do not automatically select whichever passes, or call either a full historical
reproduction. Fault injection may reactivate snapshot records outside recorded
operations; its timing must remain UNKNOWN unless independently supplied.

Plan: implement a narrow read-visibility checker with mandatory state mode; test
retirement/snapshot/history/future/pretrace cases; freeze40 cases and code/source;
check both views read-only; directly run the pinned native MemoryStore retrieval
method twice on task019 with those two declared stores; independently audit.

TRACE_PREFIX: track explicit production/retirement before the first final-turn
memory_read. Record contents/version history are not certified. Unproduced memory
records have UNASSESSED initial visibility, not silently assumed active or invalid.
PROVIDED_SNAPSHOT: use supplied memory status; report records produced at/after read
separately. This checks snapshot consistency, not historical availability.

Only memory_read is evaluated. Claim/final_answer historical citations remain
outside the guard; the earlier global reference-closure contract is unchanged.
Report missing/inactive/unassessed IDs and mode explicitly. All-visible means only
read-ID visibility, not successful retrieval ranking, semantic truth or replay.

Corpus: exactly the prior frozen40 customer cases, no selection/tuning/drop.
Metrics: per-mode visibility status; cases/status-divergent record IDs; snapshot
future-produced IDs; fault-class group counts; native task019 returned-ID sets.
No model-quality/semantic precision/C4 score. Both state views retained for every
case, including failures/unknowns. No original corpus row is rescored or changed.

Native control: task019 reconstructed native prefix has m_f002 deleted by s_013
before s_035; supplied snapshot has m_f002 active, marked injected_fault_script.
Load each into the unchanged original MemoryStore. Call find_relevant_memories
with the same actual final query/limit10/task ID. Replace only run_embedding with
a local raising fixture to exercise the documented recency fallback; count both
stub invocations and provider calls separately. All active records fit the limit,
so ID inclusion does not depend on ranking. No agent language generation or tool
lookup runs. This does not reproduce original embeddings, ordering or policy.

Acceptance gates: all40 rows with explicit modes, independent literal/SQL recount;
no historical claim rejected by this narrow checker; fixture retrieval selects
only active memories, excludes retired root under prefix and includes reactivated
root under snapshot; source/code hashes unchanged. If a gate fails, preserve it
and stop this profile without changing policy on outputs.

Budget:40 literal state/read comparisons;2 native MemoryStore loads/retrievals,
2 local failing embedding stubs,0 provider embeddings,0 model/vocabulary/tool
calls,0 native repair updates, paid$0. Raw stores/source remain RAM/Windows.

APOSD/DDIA: a pure checker owns one read-visibility decision and requires explicit
state semantics; harness owns corpus and native fixture. No implicit state blending,
snapshot migration or blanket rejection of retired evidence. Exclusive run/claim,
immutable files and hash receipts preserve both interpretations.
