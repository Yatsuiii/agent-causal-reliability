---
kind: source-note
evidence_status: PARTIALLY VERIFIED
source_url: https://arxiv.org/abs/2607.23929
captured_at: 2026-11-08
tags: [research, survey, t1, t3, repair]
---

# MemTX: Transactional Belief Commit for Stateful Agent Memory (arXiv 2607.23929)
Depth: **L1p-partial**: abstract plus full text extracted with pdftotext (5,366 words, two-column text partly scrambled); read the introduction, protocol section on typed cascading repair, test-scenario section and limitations by keyword; not read: proofs, appendices, per-baseline tables.

## Reported claims (author-reported)
A memory write is not a belief commit. Records carry evidence, permissions, provenance and validity; writes are staged in snapshot-isolated transactions and admitted through validate-and-commit; irreversible tool calls are gated on in-flight belief state; retraction (transaction abort or revocation of a committed record) walks the retracted record's transitive descendants in the derivation DAG and repairs them with typed rules, compensating reversible tool actions and recording irreversible effects as leaked. Two invariants (action-safety gating, cascade-repair completeness) are machine-checked by property-based testing and bounded enumeration of 5.5 million protocol states with zero violations. Eight baselines, five backbones from three families; ahead of all baselines with paired McNemar on four backbones and tied with the best on the fifth.

## Where it sits relative to ours
- Their scenarios are scripted with ground-truth lifecycle events ("literal record retraction" truth in the case file): 60 traps paired with 30 controls, six families (tool-result pollution, stale update, and others); the retraction trigger is part of the case schedule. So the system is evaluated on executing a retraction correctly (cascade, gating), not on diagnosing which record is faulty from evidence. That is the complementary half of ours: we test diagnosis and repair from evidence with an LLM, they test the repair machinery given a retraction.
- Overlap: typed derivation DAG and cascade repair address "derived faulty memories", which our contract only partly handles (ClawTrojan derived files, memory-rollback derived records). A joint design would let our evidence-first diagnosis feed their cascade.
- They state the gap explicitly: existing systems track maturity but none repairs what a retracted belief has contaminated. Our contribution does not duplicate the cascade, so positioning should say diagnosis from evidence, not repair execution.
- Limits stated by the authors include a static per-tool reversibility designation (a boundary that shifts at action time, such as a refund, is not modelled).

## Next
Read the evaluation section for how the baselines (LLM-judge repair) are given the fault; compare to arms F and C; then StateWise and Governed Persistent Memory for the same question (who identifies the fault).
