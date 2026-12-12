# T3: rollback, undo, transactional agents, stale memory

(Regenerated 2026-11-22 from COVERAGE.jsonl; the original theme note was deleted. Depth labels as recorded: L0 abstract/snippet only, L0+ abstract plus local read, L1p partial/summary reads, L2 method/code.)

## Link lines recovered from the transcript
- 2026-12-12 novelty check for C9 (memory verification gates, derivation certificates, read boundaries): [novelty-check-2026-12-12.md](novelty-check-2026-12-12.md)
- 2026-11-08 batch AA (stale memory detection): [batch-2026-11-08-aa-stale-memory-detection.md](batch-2026-11-08-aa-stale-memory-detection.md)
- 2026-11-08: PACMI + 2610.17544 read to L1p-partial: [pacmi-and-reasoning-contraction.md](pacmi-and-reasoning-contraction.md)
- 2026-11-08 batch AF (agent instruction files and docs): [batch-2026-11-08-af-agent-instruction-files.md](batch-2026-11-08-af-agent-instruction-files.md)
- 2026-11-08: 2608.20195 read to L1p-summary: [agent-doc-behaviour-2608.20195.md](agent-doc-behaviour-2608.20195.md)
- 2026-11-08 batch AI (consistency contracts, compensation, concurrency): [batch-2026-11-08-ai-consistency-and-compensation.md](batch-2026-11-08-ai-consistency-and-compensation.md)
- 2026-11-08 batch AK (program repair evidence): [batch-2026-11-08-ak-program-repair-evidence.md](batch-2026-11-08-ak-program-repair-evidence.md)


## Coverage entries (154)
| paper | depth | date |
|---|---|---|
| arXiv:2606.17573: Cordon semantic transactions for tool-using agents | L0 | 2026-06 |
| arXiv:2605.03409: Robust Agent Compensation (RAC) | L0 | 2026-05 |
| arXiv:2602.14849: Atomix progress-aware transactions | L0 | 2026-02 |
| arXiv:2503.11951: SagaLLM | L0 | 2025-03 |
| arXiv:2608.28363: EvoUndo | L0 | 2026 |
| arXiv:2607.27773: ChronoMem memory version control and rollback | L0 | 2026-07 |
| arXiv:2608.10502: From Faulty Memories to Corrected Actions: dependency-guided rollback repair (memory-rollback) | L1p+ | 2026-10 |
| arXiv:2610.27645: CUA-Recovery: error recovery in long-horizon computer-use agents | L1p | 2026 |
| arXiv:2603.20625: ACRFence: semantic rollback attacks in checkpoint-restore | L0+ | 2026 |
| arXiv:2610.05622: UndoBench | L0+ | 2026-11-08 |
| arXiv:2610.06830: MemPilot | L0+ | 2026-11-08 |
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
| arXiv:2607.27834: MemTxn | L0+ | 2026-11-08 |
| arXiv:2608.29381: Safe to Resume | L0+ | 2026-11-08 |
| arXiv:2607.17986: Self-State Attacks OS defenses | L0+ | 2026-11-08 |
| arXiv:2610.01073: Safety Must Survive Self-Improvement | L0+ | 2026-11-08 |
| arXiv:2610.09088: RippleCP | L0+ | 2026-11-08 |
| arXiv:2609.35366: Planarian | L0+ | 2026-11-08 |
| arXiv:2609.38648: StateFork | L0+ | 2026-11-08 |
| arXiv:2608.15939: Aborted but Not Forgotten | L0+ | 2026-11-08 |
| arXiv:2610.20100: Task-State Governance | L0+ | 2026-11-08 |
| arXiv:2610.18082: BeliefWeaver | L0+ | 2026-11-08 |
| arXiv:2608.14635: Belayer | L0+ | 2026-11-08 |
| arXiv:2608.14869: RaivenTracks | L0+ | 2026-11-08 |
| arXiv:2610.15710: Suggested Is Not Superseded | L1p-partial | 2026-11-08 |
| arXiv:2609.34242: Stashbird | L0+ | 2026-11-08 |
| arXiv:2607.01935: A-TMA ghost memory | L0+ | 2026-11-08 |
| arXiv:2609.16073: The Immutable Past | L0+ | 2026-11-08 |
| arXiv:2608.30177: Utility-risk trade-offs memory | L0+ | 2026-11-08 |
| arXiv:2610.03020: DyadMem | L0+ | 2026-11-08 |
| arXiv:2607.26637: Filesystem-based memory | L0+ | 2026-11-08 |
| arXiv:2606.22844: RaMem | L0+ | 2026-11-08 |
| arXiv:2606.09483: DCPM | L0+ | 2026-11-08 |
| arXiv:2608.26983: GraphMemix | L0+ | 2026-11-08 |
| arXiv:2608.00962: PMMC | L0+ | 2026-11-08 |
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
| arXiv:2610.18052: Can Agents Forget When Asked | L0+ | 2026-11-08 |
| arXiv:2610.28315: Disclosure Begets Disclosure | L0+ | 2026-11-08 |
| arXiv:2606.10062: Deployment-time memorization | L0+ | 2026-11-08 |
| arXiv:2608.16551: What to Remember What to Reveal | L0+ | 2026-11-08 |
| arXiv:2609.35233: EP-Mem | L0+ | 2026-11-08 |
| arXiv:2609.12320: AIM | L0+ | 2026-11-08 |
| arXiv:2608.03700: Persona skills privacy | L0+ | 2026-11-08 |
| arXiv:2610.30571: Stale Instruction Files Override the Code | L1p-partial | 2026-11-08 |
| arXiv:2606.09090: Context Rot | L0+ | 2026-11-08 |
| arXiv:2607.27250: Do Context Files Help Coding Agents | L0+ | 2026-11-08 |
| arXiv:2608.23550: When Do Not Is Not Deny | L0+ | 2026-11-08 |
| arXiv:2606.15828: Configuration Smells AGENTS.md | L0+ | 2026-11-08 |
| arXiv:2610.09264: Package hallucination via rule files | L0+ | 2026-11-08 |
| arXiv:2609.39678: Aletheia | L0+ | 2026-11-08 |
| arXiv:2610.11007: Curating always-loaded context | L0+ | 2026-11-08 |
| arXiv:2608.04661: Agent plans in OSS | L0+ | 2026-11-08 |
| arXiv:2610.25776: From Trace to Fix: Residual Task State | L0+ | 2026-11-08 |
| arXiv:2610.25776: TRACE-FIX LongH-Debug | L1p-partial | 2026-11-08 |
| arXiv:2610.05732: PACMI | L0+ | 2026-11-08 |
| arXiv:2610.17544: Many Steps into One | L0+ | 2026-11-08 |
| arXiv:2608.11632: Transactional Continuity Kernel | L0+ | 2026-11-08 |
| arXiv:2610.05176: AECG | L0+ | 2026-11-08 |
| arXiv:2608.21755: ECHO | L0+ | 2026-11-08 |
| arXiv:2609.32192: CoMemBench | L0+ | 2026-11-08 |
| arXiv:2610.05732: PACMI | L1p-partial | 2026-11-08 |
| arXiv:2610.17544: Many Steps into One | L1p-partial | 2026-11-08 |
| arXiv:2608.13921: Personal Memory No Single Answer | L0+ | 2026-11-08 |
| arXiv:2609.02265: CAPTURE | L0+ | 2026-11-08 |
| arXiv:2610.24359: MemJoin | L0+ | 2026-11-08 |
| arXiv:2610.21165: Memory-centric compression survey | L0+ | 2026-11-08 |
| arXiv:2609.30909: Machine Unlearning survey agentic | L0+ | 2026-11-08 |
| arXiv:2609.02265: CAPTURE | L1p-summary | 2026-11-08 |
| arXiv:2608.13921: TANGLE | L1p-summary | 2026-11-08 |
| arXiv:2608.20195: Agent-Friendly Documentation | L0+ | 2026-11-08 |
| arXiv:2610.21421: Agentic Instruction Categories | L0+ | 2026-11-08 |
| arXiv:2608.28497: Claude Code plugin marketplaces | L0+ | 2026-11-08 |
| arXiv:2609.32014: Methodological Harness | L0+ | 2026-11-08 |
| arXiv:2609.00065: Scientific Agent Skills | L0+ | 2026-11-08 |
| arXiv:2608.20195: Agent-Friendly Documentation behaviour | L1p-summary | 2026-11-08 |
| arXiv:2607.26076: FinCacheServe | L0+ | 2026-11-08 |
| arXiv:2607.21910: TRACE-RealWorld | L1p-summary | 2026-11-08 |
| arXiv:2606.15376: CoAgent | L1p-summary | 2026-11-08 |
| arXiv:2605.29630: Entity-Collision | L0+ | 2026-11-08 |
| arXiv:2603.08852: LDP | L0+ | 2026-11-08 |
| arXiv:2601.15311: Aeon | L0+ | 2026-11-08 |
| arXiv:2610.20245: P2Patch | L0+ | 2026-11-08 |
| arXiv:2610.19447: BenchChecker | L0+ | 2026-11-08 |
| arXiv:2607.19843: Beyond Fail-to-Pass | L0+ | 2026-11-08 |
| arXiv:2609.04909: Hallucination in LLM APR | L0+ | 2026-11-08 |
| arXiv:2606.30963: Loc2Repair | L0+ | 2026-11-08 |
