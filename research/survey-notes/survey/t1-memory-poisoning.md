# T1: memory poisoning and agent memory security

(Regenerated 2026-11-22 from COVERAGE.jsonl; the original theme note was deleted. Depth labels as recorded: L0 abstract/snippet only, L0+ abstract plus local read, L1p partial/summary reads, L2 method/code.)

## Link lines recovered from the transcript
- 2026-11-08 batch AE (memory conflict and drift): [batch-2026-11-08-ae-memory-conflict-and-drift.md](batch-2026-11-08-ae-memory-conflict-and-drift.md)
- 2026-11-08: CAPTURE + TANGLE read to L1p-summary: [capture-2609.02265-and-tangle-2608.13921.md](capture-2609.02265-and-tangle-2608.13921.md)
- 2026-11-08 batch AG (safety angles on memory/traces): [batch-2026-11-08-ag-safety-memory-channels.md](batch-2026-11-08-ag-safety-memory-channels.md)
- 2026-11-08: StegoMemory + AttnLocate read to L1p-summary: [stegomemory-2610.04589-and-attnlocate-2608.24022.md](stegomemory-2610.04589-and-attnlocate-2608.24022.md)


## Coverage entries (141)
| paper | depth | date |
|---|---|---|
| arXiv:2601.05504: Baseline memory-poisoning defenses (trust scoring, sanitization) | L0 | 2026-01 |
| arXiv:2606.04329: MPBench: systematic study of memory poisoning, 4 write channels, 6-class taxonomy | L0 | 2026-06 |
| arXiv:2607.14651: MemPoison benchmark, 1,227 hand-validated cases | L0 | 2026-07 |
| arXiv:2607.06595: GhostWriter / AM-Sentry indirect memory poisoning | L0 | 2026-07 |
| arXiv:2606.12703: SMSR certified memory defense | L0 | 2026-06 |
| arXiv:2605.29960: Trojan attacks via conversation (also named MemPoison) | L0 | 2026-05 |
| A-MemGuard: listing only, unknown | L0 | ? |
| gh:debesheedas/trojan-hippo-benchmark: Trojan Hippo: agent memory exfiltration benchmark (repo) | L0 | 2026 |
| arXiv:2610.14431: MemForm: benchmarking memory formation poisoning in LLM agents | L0+ paper, L2p repo | 2026-10 |
| arXiv:2609.13889: When Malicious Instructions Persist: persistent memory poisoning attack on harness agents | L0+ | 2026-09 |
| arXiv:2610.00450: ZoneClaw: memory zoning against persistent memory attacks | L0 | 2026-10 |
| arXiv:2605.08442: Injection-Execution Dissociation: mechanistic evaluation of persistent memory (repo junwenleong/stateful-agent-security-eval, MIT) | L1p | 2026-05 |
| arXiv:2410.02644: Agent Security Bench (ASB): attacks and defenses for LLM agents (repo agiresearch/asb, MIT, 328 stars) | L1p | 2024-10 |
| arXiv:2606.04990: From Agent Traces to Trust: survey of evidence tracing and execution provenance (repo xiaoqi-7/agent-tracing-survey) | L1p | 2026-06 |
| gh:mthamil107/purgebench: PurgeBench: poison recovery benchmark protocol and RC metric | L2p-lite | 2026 |
| arXiv:2606.01138: memorywire: memory operations wire format | L1p | 2026 |
| arXiv:2607.27080: MemSecBench: lifecycle security of agent memory incl. selective repair | L0+ | 2026 |
| arXiv:2609.34132: MemHarm: counterfactual memory regret | L0+ | 2026 |
| arXiv:2605.01970: Trojan Hippo Bench | L0+ | 2026 |
| arXiv:2609.13889: PMPA persistent memory poisoning | L0+ | 2026-11-07 |
| arXiv:2610.00450: ZoneClaw memory zoning | L0+ | 2026-11-07 |
| arXiv:2603.18043: LDP provenance paradox | L0+ | 2026-11-07 |
| arXiv:2603.02240: SuperLocalMemory Bayesian trust | L0+ | 2026-11-07 |
| arXiv:2508.08127: BlindGuard | L0+ | 2026-11-07 |
| arXiv:2603.09192: Dual-Tree Agent-RAG | L0+ | 2026-11-07 |
| arXiv:2606.10794: READER | L0+ | 2026-11-07 |
| arXiv:2610.00450: ZoneClaw static partial read | L1p-partial | 2026-11-07 |
| arXiv:2605.31042: ClawTrojan / DASGuard | L0+ | 2026-11-07 |
| arXiv:2512.16962: MemoryGraft | L0+ | 2026-11-07 |
| arXiv:2608.00426: MAPLE-Guard | L0+ | 2026-11-07 |
| arXiv:2606.27472: Supersede | L0+ | 2026-11-08 |
| arXiv:2610.02002: Mem++ | L0+ | 2026-11-08 |
| arXiv:2606.09900: Engram | L0+ | 2026-11-08 |
| arXiv:2607.23929: MemTX | L0+ | 2026-11-08 |
| arXiv:2608.12476: Governed Persistent Memory | L0+ | 2026-11-08 |
| arXiv:2610.13267: DREAM | L0+ | 2026-11-08 |
| arXiv:2608.01619: StateAuditor | L0+ | 2026-11-08 |
| arXiv:2608.25553: When Stale Constraints Go Unchecked | L0+ | 2026-11-08 |
| arXiv:2610.05241: StateWise | L0+ | 2026-11-08 |
| arXiv:2609.01852: Memory Trust Gap | L0+ | 2026-11-08 |
| arXiv:2606.25449: Reclaim Evaluation | L0+ | 2026-11-08 |
| arXiv:2610.10265: Stale, Misattributed, or Late | L0+ | 2026-11-08 |
| arXiv:2608.05906: MERIT | L0+ | 2026-11-08 |
| arXiv:2609.18304: Rollback-Induced Reflection | L0+ | 2026-11-08 |
| arXiv:2607.23929: MemTX | L1p-partial | 2026-11-08 |
| arXiv:2610.05241: StateWise | L1p-partial | 2026-11-08 |
| arXiv:2608.01619: StateAuditor | L1p-partial | 2026-11-08 |
| arXiv:2608.25553: When Stale Constraints Go Unchecked | L1p-partial | 2026-11-08 |
| arXiv:2608.12476: Governed Persistent Memory | L1p-partial | 2026-11-08 |
| arXiv:2607.06273: AgentTether | L0+ | 2026-11-08 |
| arXiv:2607.18754: AgentDebugX | L0+ | 2026-11-08 |
| arXiv:2607.01919: ElephantAgent | L0+ | 2026-11-08 |
| arXiv:2608.04574: When Memory Lies | L0+ | 2026-11-08 |
| arXiv:2607.15657: Lucid | L0+ | 2026-11-08 |
| arXiv:2606.25115: Forget to Improve | L0+ | 2026-11-08 |
| arXiv:2606.24322: TMA-NM origin-bound authority | L0+ | 2026-11-08 |
| arXiv:2607.20827: Auditing Provenance Sensitivity | L0+ | 2026-11-08 |
| arXiv:2610.17719: Keep Your Receipts / PolyGraph | L0+ | 2026-11-08 |
| arXiv:2610.28987: PerMIT | L0+ | 2026-11-08 |
| arXiv:2608.10509: MAP-Graph | L0+ | 2026-11-08 |
| arXiv:2608.02843: MutMem | L0+ | 2026-11-08 |
| arXiv:2609.25054: Memory of Memory / P-Mem | L0+ | 2026-11-08 |
| arXiv:2606.22030: Nous belief memory | L0+ | 2026-11-08 |
| arXiv:2607.03516: AGL-1 | L0+ | 2026-11-08 |
| arXiv:2609.29647: AgentKernel | L0+ | 2026-11-08 |
| arXiv:2609.17648: Trust propagation multi-agent | L0+ | 2026-11-08 |
| arXiv:2607.05844: StateFuse | L0+ | 2026-11-08 |
| arXiv:2609.34134: StateGuard | L0+ | 2026-11-08 |
| arXiv:2609.34603: After the Fix | L0+ | 2026-11-08 |
| arXiv:2606.17182: Concurrency anomalies multi-agent memory | L0+ | 2026-11-08 |
| arXiv:2609.36130: DerivAudit / Memory Is a Derivation | L0+ | 2026-11-08 |
| arXiv:2609.32495: Hearsay | L0+ | 2026-11-08 |
| arXiv:2608.16032: Proof-of-Execution Memory | L0+ | 2026-11-08 |
| arXiv:2607.23999: ContainmentBench | L0+ | 2026-11-08 |
| arXiv:2609.08062: ResidualAuth | L0+ | 2026-11-08 |
| arXiv:2606.06240: TOKI | L0+ | 2026-11-08 |
| arXiv:2609.04875: Forgetting Without Restarting | L0+ | 2026-11-08 |
| arXiv:2608.28502: Instruction Self-Arbitration | L0+ | 2026-11-08 |
| arXiv:2608.29605: Hindsight Memory-PRM | L0+ | 2026-11-08 |
| arXiv:2609.01235: MutMem-V2 | L0+ | 2026-11-08 |
| arXiv:2608.29606: Agent Zero Memory | L0+ | 2026-11-08 |
| arXiv:2605.09934: TRACER | L0+ | 2026-11-08 |
| arXiv:2610.00093: Safety in Self-Evolving Agents survey | L0+ | 2026-11-08 |
| arXiv:2610.22209: Beyond Downstream QA / FEB-30 | L0+ | 2026-11-08 |
| arXiv:2608.07429: TEPA | L0+ | 2026-11-08 |
| arXiv:2609.03340: Planfence / derivation currency | L0+ | 2026-11-08 |
| arXiv:2609.33517: TRACE memory validity | L0+ | 2026-11-08 |
| arXiv:2606.13174: Compiling user corrections into enforcement | L0+ | 2026-11-08 |
| arXiv:2606.24535: Governed Shared Memory | L0+ | 2026-11-08 |
| arXiv:2610.04083: Self-Propagating Misalignment | L0+ | 2026-11-08 |
| arXiv:2609.19587: Red-Teaming Auto Mode | L0+ | 2026-11-08 |
| arXiv:2607.05189: WhisperBench / MemGhost | L0+ | 2026-11-08 |
| arXiv:2608.03509: SkillJack | L0+ | 2026-11-08 |
| arXiv:2608.09577: ElasticBack | L0+ | 2026-11-08 |
| arXiv:2606.20922: Think Twice Before You Act | L0+ | 2026-11-08 |
| arXiv:2609.37468: Backdoor in the Loop | L0+ | 2026-11-08 |
| arXiv:2608.11295: Backdoor Decontamination Dynamics | L0+ | 2026-11-08 |
| arXiv:2607.28103: MIND | L0+ | 2026-11-08 |
| arXiv:2607.05029: FARMA forged reasoning | L0+ | 2026-11-08 |
| arXiv:2609.16098: Universal Defenses tool agents | L0+ | 2026-11-08 |
| arXiv:2609.11952: ChemMat-AgentSafetyBench | L0+ | 2026-11-08 |
| arXiv:2609.11060: Environment-probing curation | L1p-partial | 2026-11-08 |
| arXiv:2608.11436: Honeytokens under shared memory | L0+ | 2026-11-08 |
| arXiv:2607.08032: Rate-distortion view of memory compaction | L0+ | 2026-11-08 |
| arXiv:2609.32256: LAM lossy agent memory | L0+ | 2026-11-08 |
| arXiv:2608.22310: HERO | L0+ | 2026-11-08 |
| arXiv:2608.03463: LeanMem | L0+ | 2026-11-08 |
| arXiv:2607.22690: LazyMem | L0+ | 2026-11-08 |
| arXiv:2609.05553: EdgeMem | L0+ | 2026-11-08 |
| arXiv:2606.12411: Context-driven incremental compression | L0+ | 2026-11-08 |
| arXiv:2609.01111: ClinTraceBench | L0+ | 2026-11-08 |
| arXiv:2608.01558: Trajectory assurance | L0+ | 2026-11-08 |
| arXiv:2608.06862: SynChain | L0+ | 2026-11-08 |
| arXiv:2610.05943: Runaway Reaction | L0+ | 2026-11-08 |
| arXiv:2606.19191: PhantomSkill | L0+ | 2026-11-08 |
| arXiv:2606.00925: Skill ecosystem security benchmark | L0+ | 2026-11-08 |
| arXiv:2609.36879: SKILLLITE | L0+ | 2026-11-08 |
| arXiv:2606.11671: Runtime Skill Audit | L0+ | 2026-11-08 |
| arXiv:2606.23416: Malicious skills via attention | L0+ | 2026-11-08 |
| arXiv:2610.30571: Stale Instruction Files Override the Code | L1p-partial | 2026-11-08 |
| arXiv:2606.09090: Context Rot | L0+ | 2026-11-08 |
| arXiv:2607.27250: Do Context Files Help Coding Agents | L0+ | 2026-11-08 |
| arXiv:2608.23550: When Do Not Is Not Deny | L0+ | 2026-11-08 |
| arXiv:2606.15828: Configuration Smells AGENTS.md | L0+ | 2026-11-08 |
| arXiv:2610.09264: Package hallucination via rule files | L0+ | 2026-11-08 |
| arXiv:2609.39678: Aletheia | L0+ | 2026-11-08 |
| arXiv:2610.11007: Curating always-loaded context | L0+ | 2026-11-08 |
| arXiv:2608.04661: Agent plans in OSS | L0+ | 2026-11-08 |
| arXiv:2608.13921: Personal Memory No Single Answer | L0+ | 2026-11-08 |
| arXiv:2609.02265: CAPTURE | L0+ | 2026-11-08 |
| arXiv:2610.24359: MemJoin | L0+ | 2026-11-08 |
| arXiv:2610.21165: Memory-centric compression survey | L0+ | 2026-11-08 |
| arXiv:2609.30909: Machine Unlearning survey agentic | L0+ | 2026-11-08 |
| arXiv:2609.02265: CAPTURE | L1p-summary | 2026-11-08 |
| arXiv:2608.13921: TANGLE | L1p-summary | 2026-11-08 |
| arXiv:2610.04589: StegoMemory | L0+ | 2026-11-08 |
| arXiv:2608.24022: What Guides the Agent | L0+ | 2026-11-08 |
| arXiv:2610.08668: Semantic Behavioral Watermarking | L0+ | 2026-11-08 |
| arXiv:2610.10657: Beyond Owls subliminal learning | L0+ | 2026-11-08 |
| arXiv:2610.04589: StegoMemory | L1p-summary | 2026-11-08 |
| arXiv:2608.24022: AttnLocate | L1p-summary | 2026-11-08 |
- 2026-12-15 (month-batch slot 3) LongMemEval knowledge updates and abstention, LoCoMo, LLM knowledge conflicts (the mirage sits between KU, update reachable, and ABS, fact never stated; a sole typed line is believed as sole counter-memory is): [longmemeval-and-knowledge-conflicts.md](longmemeval-and-knowledge-conflicts.md)

- 2026-12-16: wide-scope lanes prior art (failure attribution, handoff relays, drift, compaction; all L0): [wide-scope-lanes-prior-art.md](wide-scope-lanes-prior-art.md)
- 2026-12-18 (daily tick): WD, HC and CM prior art past the snippet (STALE and DriftBench L1p-partial, multi-hop relays 2607.09678 L1p-summary, 2611.18642 L0+, COMPINT 2608.11242 L1p-partial): [drift-relay-compaction-prior-art-wd-hc-cm.md](drift-relay-compaction-prior-art-wd-hc-cm.md)
- 2026-12-24 (daily tick): compaction loss without long contexts, and authority cues (Governance Decay 2606.22528 L1p, Compaction Cliff 2608.22752, MAST 2503.13657 and Memory Trust Gap 2609.01852 L1p-partial, 2609.11024 and 2605.27157 L0+): [compaction-regime-and-authority-cues.md](compaction-regime-and-authority-cues.md)
- 2026-12-25: stale evidence and obsolete memory (Stale-Document Poisoning, Obsolete Facts in Agent Memory, both L0+): [wide-lanes-related-work-2026-12-25.md](wide-lanes-related-work-2026-12-25.md).
