# UndoBench, arXiv 2610.05622 (tradertanmay/undobench; HF TanmaySah/undobench; licence field NOASSERTION; found 2026-11-08 by README text search of the crawl)
Depth: **L0+** (abstract from the local mirror plus README; code, data and body not read).

## Reported claims (author-reported)
Benchmark of 36 base workflows and 36 fault scenarios across 8 enterprise domains that separates task competence from recovery capability by paired counterfactual trials under identical seeds (nominal CONTROL against transport-fault FAULT), with wire-level effect-history and environment-state oracles. Conditional Recovery Success Rate (CRSR) conditions recovery on competence. Frozen lost-acknowledgment study on 12 held-out test workflows (two open-weight models, two frameworks, three recovery paradigms, 5,760 executions): nominal competence 83.54%, CRSR 46.72%; naive retry produced duplicate external effects in 53.33% of trials. Recovery is phase-dependent: before mutation methods look alike; during partial mutation naive retry, per-call idempotency and zero-privilege journaling collapse on composite workflows; after commit but before acknowledgment, verification and server-side idempotency help most. Extensions to commercial API models reproduce the separation.

## Relevance to our line
- Lane difference: UndoBench is about action-level recovery from execution faults (duplicate side effects), ours is repair of corrupted agent memory/state from evidence. Shared structure: a competence-conditioned recovery metric and counterfactual pairing; our clean-twin (MemForm), amendment-removal (EAL arm C) and nominal controls play the same role of separating "can do the task" from "can recover".
- Useful borrowing: report recovery conditioned on competence (our analogue: repair success given the reader answers correctly with clean memory) and add phase-dependence (fault before, during, after the memory write).
- Caution: UndoBench's headline numbers are the authors'; the benchmark is new (Oct 2026), not independently replicated. No claim imported.

## Also read this pass (L0+): MemPilot 2610.06830 (viktoraxelsen/mempilot, Apache-2.0)
RL-trained policy that chooses between retrieving from query-agnostic memory and delegating query-specific curation of raw multimodal history to heterogeneous LLMs/VLMs under cost/latency preferences. Off-lane (memory construction efficiency, not repair).
