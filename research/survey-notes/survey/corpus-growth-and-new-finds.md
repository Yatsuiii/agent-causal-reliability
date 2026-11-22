---
kind: survey-note
evidence_status: PARTIALLY VERIFIED
updated: 2026-11-07
tags: [research, survey, corpus-search]
---

# Corpus search over all arXiv cs metadata: field growth and new finds (2026-11-07)

[Survey index](README.md) · [Synthesis](synthesis-authority-and-repair.md)

## Method and limits

A full-text index (SQLite FTS5, porter stemming, BM25) over the title and abstract of 1,049,082 arXiv computer-science and stat.ML papers (an October 2026 Hugging Face metadata mirror plus the August to November 2026 OAI harvest; the mirror is not arXiv itself). Months come from the arXiv id prefix (first submission). Themes are keyword queries over agent or LLM context, so the counts are **upper bounds of keyword matches, not validated topic membership** (T2, T5 and T6 pick up generic terms like authority, monitoring and audit). 2026 Oct to Nov is partial.

## Keyword-matched papers per quarter

| Quarter | T1 memory poisoning | T2 authority/provenance | T3 rollback/undo | T4 attribution/replay | T5 oversight/control | T6 audit/accountability | all cs |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2025 Q1 | 28 | 237 | 27 | 45 | 279 | 108 | 34,753 |
| 2025 Q2 | 64 | 336 | 40 | 81 | 436 | 197 | 39,558 |
| 2025 Q3 | 64 | 337 | 56 | 109 | 436 | 279 | 38,641 |
| 2025 Q4 | 92 | 373 | 84 | 129 | 588 | 383 | 39,978 |
| 2026 Q1 | 235 | 654 | 149 | 259 | 688 | 628 | 43,264 |
| 2026 Q2 | 392 | 1,143 | 295 | 456 | 1,098 | 1,323 | 52,948 |
| 2026 Q3 | 502 | 1,633 | 443 | 596 | 1,077 | 1,776 | 53,697 |
| 2026 Oct-Nov (partial) | 157 | 490 | 175 | 220 | 373 | 481 | 17,672 |

Reading (inference): all themes grow far faster than the corpus. As a share of cs papers, T1 rose from about 0.08% (2025 Q1) to about 0.93% (2026 Q3) and T3 from about 0.08% to about 0.83%, roughly an eleven-fold rise in share in six quarters. Memory security and recovery are crowded and fast-moving, so related work must be tracked continuously and a claim should lean on a tested, well-defined contribution rather than on topic novelty.

## New finds (abstract-level, L0+: abstracts read from the local metadata mirror; nothing else read)

These did not come from the code-link screen: several have no code link or README.
- **MemSecBench** (2607.27080, cs.CR/cs.AI): lifecycle benchmark, 310 cases from 48 realistic contexts, a Write-Execute-Forget protocol, seven lifecycle checkpoints, a 24-configuration matrix (two harnesses, four memory backends, three LLM backends). Author-reported: malicious memory persists in 84.2% of cases, the full Write-Execute chain succeeds in 50.3%, 56.1% of successfully poisoned cases achieve selective repair, and the stack changes selective repair by up to 41.3 points. Closest public benchmark to our repair question. Data and code availability UNKNOWN (no repo found by name search).
- **ACRFence** (2603.20625, cs.CR): semantic rollback attacks in agent checkpoint-restore: after restore an agent re-synthesizes slightly different requests that servers treat as new, causing duplicate payments and reuse of consumed credentials ("Action Replay" and "Authority Resurrection"); proposes recording irreversible effects and enforcing replay-or-fork on restore. Relevance: **repair by rollback can resurrect revoked authority**, a governance hazard for any recovery action.
- **Janus** (2609.38266, cs.CR/cs.AI/cs.DC): evidence-before-effect sagas: proposals, verdicts and validator answers are durable in a signed, hash-chained log before a step may run; gates are pure functions of that log; auditors re-derive verdicts offline from the log and one public key; evaluated under crash injection and on a lending workflow. Relevance: the evidence-before-effect principle resembles our contract (cited evidence must exist before a write) with a tamper-evident log.
- **MemHarm / counterfactual memory regret** (2609.34132, cs.AI): defines attack severity as the paired increase in expected downstream loss versus clean memory. Metric idea for repair: downstream loss against a clean-memory reference (compare our MemForm end-to-end metric, which lacked headroom).
- **Trojan Hippo Bench** (2605.01970, cs.CR/cs.AI; Tramer and Wagner among authors): dynamic benchmark for dormant persistent-memory attacks via a single untrusted tool call, with adaptive red-teaming and security-utility analysis.

## Next

Build a dedup against the 26 source notes already written, then read the top corpus matches for T1 and T3 at L1p; test whether MemSecBench releases data for a repair track; record the corpus-search method in the survey protocol.
