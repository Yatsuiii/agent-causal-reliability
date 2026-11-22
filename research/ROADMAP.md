# Year roadmap (drafted 2026-11-08, day ~17 of a year that started 2026-10-20; revise at each phase boundary)
Mission (fixed): causal reliability and recovery of long-horizon autonomous agents; the user's aim is to learn, become an AI-safety / AI-system-governance researcher, and publish strong, useful results after about a year. Hypotheses may change; the mission does not.

## Phase 1, Oct to Dec 2026: foundations and a first honest result (in progress)
Done: native memory-repair contract, authority/stale/evidence-kind findings, EAL-Bench ledger arms (five models), completeness caveat result, realistic stale-instruction-file demonstration, survey of about 330 sources.
Remaining: independent human check of label samples; a second independent family for the caveat result; repeats with intervals for the headline cells; a short, honest checkpoint note (REPORT_DRAFT.md) at the end of Phase 1.
Exit criterion: one claim that survives repeats and a label check, written down with its limits.

## Phase 2, Jan to Mar 2027: fresh held-out evidence and realistic data
A fresh preregistered held-out set not used for any design choice (candidates: another EAL domain with mapped history, FEB-30, WhisperBench, stale-docs data variants); harder stale-instruction versions (large context, partially stale lines, finding stale lines without a bullet list, clean twins, grep baseline); larger-codebase and multi-file memory directories; a human-annotated label set (anchoring-aware design).
Exit criterion: the caveat/abstention result holds on data not used for design, or the failure is characterised.

## Phase 3, Apr to Jun 2027: a usable system
Reference implementation of the evidence-first repair contract (cited evidence, three-way verdict, completeness conditions, authenticity checks, exact replay scoring where a ledger exists) plus a rerunnable eval harness; resolution of NEEDS-CONFIRMATION items (read-only probes, user turns without over-strict rules); integration test on a real coding-agent harness if available.
Exit criterion: a stranger can rerun the harness and get the same table.

## Phase 4, Jul to Sep 2027: the safety extension
Memory as a channel for adaptation and misalignment (intervention history, self-written goals, compaction that drops detail): what a repair contract can and cannot cover; control-style evaluations with persistent memory; limits of evidence-following repairers when the faulty state has no contradicting evidence.
Exit criterion: a defensible threat model and at least one experiment on a case where repair provably cannot work, with the reason.

## Phase 5, Oct 2027: write-up
One paper (and a short practitioner note). Related work as accurate citation; every claim labelled VERIFIED / PARTIALLY VERIFIED / ASSUMPTION; failures reported.

## Pacing and resources
Compute: the Meta pool is finite (read live at $99.44 on 2026-11-08, floor $50 per the user); Fireworks and Baseten are closed. Rule: tracked spend at most about $5 per day, each experiment preregistered and justified by the uncertainty it reduces; prefer offline work, reading and harness building; look for additional free credits or compute grants early in Phase 2 (user decision).
Survey: the crawl and index are infrastructure for the whole year; refresh arXiv monthly, GitHub incrementally; do not read in proportion to size, read to answer questions.
Review points: end of each phase, re-ask "would we start this today", and prefer BUILD / CAUTION / PIVOT / SHELVE / KILL per the evidence (the mission itself is never shelved).
