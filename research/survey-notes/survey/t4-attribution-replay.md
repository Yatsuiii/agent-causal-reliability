# T4: failure attribution, replay, counterfactuals

(Regenerated 2026-11-22 from COVERAGE.jsonl; the original theme note was deleted. Depth labels as recorded: L0 abstract/snippet only, L0+ abstract plus local read, L1p partial/summary reads, L2 method/code.)

## Link lines recovered from the transcript
- 2026-11-08: 2610.09581 (closest empirical neighbour: unsupported assertions under missing binding) and ClaimReceipt: [evidence-binding-2610.09581-and-claimreceipt-2609.01992.md](evidence-binding-2610.09581-and-claimreceipt-2609.01992.md)


## Coverage entries (28)
| paper | depth | date |
|---|---|---|
| arXiv:2609.20625: Chronicle: cut-point replay for regression testing of LLM agents | L1p | 2026 |
| arXiv:2609.35659: Tracekit | L0+ | 2026-11-07 |
| arXiv:2610.04838: MemTrace | L0+ | 2026-11-07 |
| arXiv:2607.07702: STRACE | L0+ | 2026-11-07 |
| arXiv:2605.07021: Behavior Cue Reasoning | L0+ | 2026-11-07 |
| arXiv:2610.28303: Reward Misspecification Degrades CoT Monitorability | L0+ | 2026-11-07 |
| arXiv:2603.28590: MonitorBench | L0+ | 2026-11-07 |
| arXiv:2606.08275: Causal Agent Replay | L0+ | 2026-11-08 |
| arXiv:2608.25920: Repair or Resample / SymTrace | L0+ | 2026-11-08 |
| arXiv:2608.20627: AgenticRAG-FP | L0+ | 2026-11-08 |
| arXiv:2608.17756: D2ACCI | L0+ | 2026-11-08 |
| arXiv:2606.09071: REFLECT | L0+ | 2026-11-08 |
| arXiv:2609.26911: TwinCheck | L0+ | 2026-11-08 |
| arXiv:2609.32498: DAAF | L0+ | 2026-11-08 |
| arXiv:2606.14805: Zero-Replay Debugging | L0+ | 2026-11-08 |
| arXiv:2609.13463: RCA as search problem | L0+ | 2026-11-08 |
| arXiv:2608.02026: HPFA | L0+ | 2026-11-08 |
| arXiv:2607.16999: Counterfactual Shapley | L0+ | 2026-11-08 |
| arXiv:2610.25776: From Trace to Fix: Residual Task State | L0+ | 2026-11-08 |
| arXiv:2608.15242: LongRCA Bench | L0+ | 2026-11-08 |
| arXiv:2608.05212: SearchAuditor | L0+ | 2026-11-08 |
| arXiv:2608.29646: Cascade Failure Attribution | L0+ | 2026-11-08 |
| arXiv:2608.09153: TRACE context engineering | L0+ | 2026-11-08 |
| arXiv:2610.25776: TRACE-FIX LongH-Debug | L1p-partial | 2026-11-08 |
| arXiv:2610.09581: Correct Answers Unsupported Findings | L1p-partial | 2026-11-08 |
| arXiv:2609.01992: ClaimReceipt | L1p-partial | 2026-11-08 |
| arXiv:2610.04589: StegoMemory | L1p-summary | 2026-11-08 |
| arXiv:2608.24022: AttnLocate | L1p-summary | 2026-11-08 |

- 2026-12-16: wide-scope lanes prior art (failure attribution, handoff relays, drift, compaction; all L0): [wide-scope-lanes-prior-art.md](wide-scope-lanes-prior-art.md)
- 2026-12-16 (daily tick): self-check vs fresh auditor for FP/C10 (Who&When L1p-summary, Self-Correction Bench L1p-summary, 2610.34577 L1p-partial, others L0+) and the FPX confound: [self-check-vs-fresh-auditor-fp.md](self-check-vs-fresh-auditor-fp.md)
- 2026-12-18 (daily tick): WD, HC and CM prior art past the snippet (STALE and DriftBench L1p-partial, multi-hop relays 2607.09678 L1p-summary, 2611.18642 L0+, COMPINT 2608.11242 L1p-partial): [drift-relay-compaction-prior-art-wd-hc-cm.md](drift-relay-compaction-prior-art-wd-hc-cm.md)
- 2026-12-24 (daily tick): compaction loss without long contexts, and authority cues (Governance Decay 2606.22528 L1p, Compaction Cliff 2608.22752, MAST 2503.13657 and Memory Trust Gap 2609.01852 L1p-partial, 2609.11024 and 2605.27157 L0+): [compaction-regime-and-authority-cues.md](compaction-regime-and-authority-cues.md)
- 2026-12-25: self-check vs fresh context (Self-Attribution Bias, Self-Correction Illusion, Deception by Omission, Cross-Context Review) and silent tool faults; corrects the C10 novelty statement: [wide-lanes-related-work-2026-12-25.md](wide-lanes-related-work-2026-12-25.md).
- 2026-12-25 (overnight, FP lane): silent tool errors and self-attribution bias (2603.04582, 2610.27777, 2609.37153, 2612.04866, 2610.08097, all L1p-partial): [silent-tool-errors-and-self-attribution-fp.md](silent-tool-errors-and-self-attribution-fp.md)
- 2026-12-25 (overnight, FP lane): repairs that satisfy the check (AccountingBench, FinBalance 2606.15949, RCA agents 2608.21310, patch overfitting L0): [repairs-that-satisfy-the-check-fp.md](repairs-that-satisfy-the-check-fp.md)
- 2026-12-25 (FP lane): several culprits fit the check, and repairs fitted to it (Tamhane and Mah 1985, de Kleer and Williams, ambiguity groups, patch overfitting, One Reflex, MP-Bench, EvidenceTree; L0 to L1p-partial): [ambiguous-diagnosis-and-fitted-repairs-fp.md](ambiguous-diagnosis-and-fitted-repairs-fp.md)
- 2026-12-25 (overnight batch): noticing without acting, and rules that survive compaction but change meaning (15 papers, L1p-partial or L0+): [noticing-vs-acting-and-rule-distortion-wd-cm.md](noticing-vs-acting-and-rule-distortion-wd-cm.md)
- 2026-12-25 (second batch): the form of a self-check, read-back in code, summaries that change rules (19 papers, L1p-partial or L0+): [self-check-form-and-readback-wd-cm.md](self-check-form-and-readback-wd-cm.md)
- 2026-12-25 (third batch): one negation over several rules, no earlier test found (3 papers read in part): [shared-negation-lists-cm.md](shared-negation-lists-cm.md)
