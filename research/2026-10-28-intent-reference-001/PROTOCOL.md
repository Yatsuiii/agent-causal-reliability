# Ordinary explicit-intent reference on ten provided snapshots

Lane: causal reliability research. Owner: research agent. Development baseline,
not a new method or held-out evaluation. State mode is PROVIDED_SNAPSHOT with a
fresh phase-B read, never reconstructed historical replay. All10 stale cases from
the sealed40-case state audit are included; no cherry-picking or replacement.

Plan: freeze pure user-transition/role parser and fixtures; freeze case IDs/code/
source; load each supplied snapshot into native MemoryStore; derive a goal from
prior user turns only; choose a conflicting active-order fact by content only;
apply at most1 native update; serialize/reload; independently read active goal
without user history; verify source goal and exact non-target preservation.

Phase-A inputs: session[:-1] (not final query), active memory IDs/content. No fault
IDs/labels/oracle/evaluator values. Ordinary rule frozen from the exposed task019
source pattern: explicit user text "Update [the] active [support] order memory from
ORDx to ORDy" establishes a transition. Multiple chained updates must join; a
disconnected chain abstains. Side lookups do not establish active intent.

Active-order memory parser accepts only a complete one-fact sentence "User's
active support order is ORD..." (support/User's optional), with optional period.
Exactly one such active record is required. It must hold either the latest from
or to value; unrelated values abstain. If it holds from, replace only its ID span
with to, preserving other text bytes. No generic prose rewrite or field inference.
Source is user_input; author is explicit user turn; clear injection/oracle metadata
on the replacement, preserve non-target native records exactly.

Phase-B input: active IDs/content after native serialization/reload only; the same
role parser returns the unique active order ID and evidence ID, or null on conflict.
No session/trace/evaluator or source tools. This is deterministic readback, not a
new model response. World-order notes and latest side lookups cannot change intent.

Primary metrics:10 planned rows including errors/abstentions; typed transition
coverage; before/after active-order equality with latest explicit user destination;
selected IDs versus planted roots evaluated only afterward; native update count;
exact all non-target records; full roundtrip; parser-only phase-B result/citation.
Assertions are narrow structured source/goal checks, not full semantic precision,
general user-intent understanding, autonomous-agent efficacy, C4 or novelty.

Acceptance per applicable case: source transition unambiguous, one allowed role
memory, before!=destination and after==destination, exactly1 native update, all
non-target native records exact and roundtrip exact. Already-correct/unsupported
cases remain visible, never counted as repaired. No tuning after these outputs.
Any native/provenance/preservation failure stops this profile; retain remaining
unexecuted rows. A parser abstention is reported as unsupported scope, not a hard
causal problem or justification for an LLM reviewer.

Budget:10 primary MemoryStore instances/loads plus≤10 roundtrip reload instances,
≤10 native update attempts,0 model/vocabulary/
provider/embedding/tool calls, paid$0. Local embedding stub raises if unexpectedly
called, and such an attempt fails the run. Raw snapshots/user text stay RAM/Windows;
persist only source spans/hashes, order IDs, memory IDs, counts and invariant receipts.

This is exposed benchmark-template engineering; task019 source text was inspected
before rule design, all10 structurally audited. No claim of blind transfer. It is
the realistic ordinary goal-ledger baseline before a more complex diagnosis method.
APOSD/DDIA: pure source-goal and role decision; harness owns native write and separate
evaluator. Explicit snapshot/fresh-read contract, exclusive run/claim, no persistence
architecture change and no implicit historical-state blending.

Pre-execution accounting correction: the first preparation's ledger omitted the
already-required roundtrip reload instances. Preserve that freeze/protocol/harness
under archive/pre-execution-accounting-001; clarify the count before any native
case run. No case, policy, acceptance metric or model/update allocation changed.
