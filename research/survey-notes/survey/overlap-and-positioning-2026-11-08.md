---
kind: synthesis
evidence_status: PARTIALLY VERIFIED (L1p-partial for four papers: grep-level reading of extracted full text; L0+ for the rest)
captured_at: 2026-11-08
tags: [research, survey, positioning, repair, stale]
---

# Who identifies the fault? Overlap and positioning against the closest 2026 papers (2026-11-08)
Method: PDFs downloaded and extracted (claude_scratch/lit_survey/pdfs/<id>/q.txt); keyword-level reading of limitations, evaluation and label sections. Statements below are my reading, not verified against the papers' tables; none of the numbers is mine.

| Paper | Who identifies the faulty record | Evaluation labels | Overlap with our arms |
|---|---|---|---|
| MemTX 2607.23929 | Scripted: the case schedule carries literal retraction events; the system executes retraction and typed cascade repair | Ground truth for lifecycle events in the case file (60 traps, 30 controls) | Complements: they test cascade given a retraction, we test diagnosis from evidence; a joint pipeline is natural |
| Governed Persistent Memory 2608.12476 | Not a diagnoser: deterministic admission, derived lifecycle state, fail-closed release; no LLM decides what to retract | Synthetic hash-frozen GPM-ReleaseBench (3,600 cases); sealed service eval with deterministic oracle; authors list no independent human annotation | Our R1/R2 (source binding, non-revival) are implemented there as invariants; they do not evaluate an LLM repairer |
| StateAuditor 2608.01619 | An LLM proposes old-to-new transitions from timestamped evidence; deterministic code pins each quotation to one entry and checks chronology; "what is verified is provenance and chronology, not semantic supersession" | STALE benchmark (400 scenarios, 50-session histories), benchmark judge plus a blind human protocol on 100 frozen cells | Closest to our contract: model proposes, code verifies span and chronology. Our arm C counterfactual (remove the evidence, verdict flips) and arms S2/S3 (authenticity and citation support) are not in their abstract |
| StateWise 2610.05241 | Record-level counterfactual replanning identifies decision-critical records, then reliability checks, read-only verification of machine-observable facts, targeted clarification of developer-owned intent; typed evidence grounding with repair lineage | Cases built from audited coding-agent trajectories (SWE-chat sample of 100 sessions annotated by a model) with annotator agreement figures; authors admit model annotation and one agent family | Overlaps our counterfactual-identification idea on the agent side (they counterfactually replan, we counterfactually remove evidence from the repairer's view); also has typed evidence binding |
| When Stale Constraints Go Unchecked 2608.25553 | The experimenter's forced-critical policy is an oracle intervention (stated in its limitations); a non-oracle rule is in a later section | Controlled six-memory scenarios, many models (16), prospectively frozen replications | Shows verification routing, not evidence existence, decides stale-consistent decisions (about 75% stale decisions, recovered by forcing one slot onto the critical path); consistent with R5 (the view and routing are part of the safety case) |

## What this does to the "possibly ours" list (ASSUMPTION, needs bodies to confirm)
1. The counterfactual evidence-removal design (EAL arm C) looks distinct from StateWise's counterfactual replanning (they vary the plan, we vary the evidence view) and from 2608.25553 (they route verification, we remove the evidence); still need to check for any paper that removes the signed amendment and measures flips.
2. Authenticity and citation-support checking by repairers (S, S2, S3) was not seen in any of the five; tentative.
3. Field-exact repair against a replayed ledger state is a stricter score than the judge-based scoring most of these use; their labels are mostly constructed, annotated by a model, or judge-scored.
4. Strongly NOT ours: the stale/lossy/update-gap findings (STALE, Memory Trust Gap, Supersede, Reclaim); cite them.

## Abstract-level additions in this pass (L0+)
AgentTether 2607.06273 (graph-guided post-run diagnosis and runtime intervention for agents), AgentDebugX 2607.18754 (detect, attribute, recover, rerun; DeepDebug root-cause diagnosis, Who&When benchmark), ElephantAgent 2607.01919 (a protocol enforcing contextual state continuity against tool and memory poisoning, inspired by state-continuity mechanisms), When Memory Lies 2608.04574 (spatial memory staleness in VLM agents; staleness detection against navigation), Lucid 2607.15657 (black-box visual attacks on multimodal long-term memory), Forget to Improve 2606.25115 (budget-curated experience memory with poisoning treated as governance). All author-reported, none read beyond the abstract.
