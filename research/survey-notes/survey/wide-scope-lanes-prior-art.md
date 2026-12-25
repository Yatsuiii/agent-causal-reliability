# Prior art for the five wide-scope lanes (2026-12-16; depth L0 snippet for every entry: search-result summaries only, nothing opened)
Purpose: bound novelty for FP, HC, WD, CM before their first runs. Every number below is author-reported as relayed by a search snippet; read before citing.
## FP (failure attribution, error propagation)
- Who&When (Zhang et al., 2025; arXiv 2505.00212): failure logs from 127 multi-agent systems with decisive-step labels; best step accuracy reported around 53.5 percent. Who&When Pro (Liu et al., 2026) adds 12,326 failed runs with injected errors.
- EMFA (2610.11600, error-propagation modeling with counterfactual verification), DeFA (2610.01256, dependency-guided), SOAP (2610.13105, 'downstream contamination' without step labels), StepFinder (2606.03467), CHIEF, and a gated-judge paper (2612.08485).
- Gap our FP result touches: these attribute failures with a separate attributor. FP compares the agent's own diagnosis with a fresh auditor on the same log and finds the agent's own check verifies procedure, not outcome (subtle fault: self 1/12, auditor 11/12).
## HC (handoff chains)
- Multi-hop relay format effects (2607.09678), 'Agents cannot hand over what they have not yet understood' (2611.18642), transmission-chain degradation, practitioner reports that qualifiers die first; MAST taxonomy (about 37 percent of multi-agent failures as inter-agent misalignment, via a blog).
- Gap: HC found caveats and amendments survive; the failure is authority weighting (a stale signed copy beats an accurate unsigned peer note).
## WD (unrecorded drift)
- STALE (2605.06527; 400 conflict scenarios, best model 55.2 percent), DRIFTBENCH in 'Skill drift is contract violation' (2605.10990; eight drift types, false-alarm tests), ScrambleToolBench (2608.02358; completion 93 to 3 percent under drift plus transient failures), EvoBelief (NeurIPS 2026, falsifiable beliefs).
- Gap: graded clue strength crossed with lookup availability, counting wrong actions after the first symptom.
## CM (compaction)
- 'Lost in Compaction' (COMPINT; compactors keep about 17 percent of session constraints), 'What Compression Preserves' (NeurIPS 2026; tau-bench and AppWorld), CompAct-Bench (2611.25673), 'Benchmarks are surprisingly compaction-friendly' (2610.31778), memory survey 2603.07670 (summarisation drift).
- Our CM: no loss at 9 rules for two Meta models; CM2 tests 30 rules.
## IG (internals): Plato's Key (Hazy Research blog, L0) and the PK0 pilot note. Update 2026-12-19: lane reading done, see internal-unanswerability-probes-ig.md (2610.08413, 2310.11877, 2508.18760, 2410.02707; answerability under missing context is linearly decodable; the IG novelty is the relational gap and the steering test).
Next reading: Who&When and SOAP done 2026-12-16 (see self-check-vs-fresh-auditor-fp.md); still open COMPINT (CM), STALE and DRIFTBENCH (WD), 2607.09678 (HC) to L1p before any write-up.
Update 2026-12-18: STALE, DriftBench, 2607.09678, 2611.18642 and COMPINT read past L0; see drift-relay-compaction-prior-art-wd-hc-cm.md (C11 gap holds, C12 convergent with STALE on recognition without action, C13 null explained by short rule-dense sessions).
Update 2026-12-24: Governance Decay, Compaction Cliff and MAST read past L0; see compaction-regime-and-authority-cues.md (C13's length-only explanation withdrawn; C11 gap holds, MAST has no authority-conflict mode).
Update 2026-12-25: second pass over all lanes, about 40 papers; C10 self-vs-fresh gap is a replication, C12 is well covered, C11 gap holds; see [wide-lanes-related-work-2026-12-25.md](wide-lanes-related-work-2026-12-25.md).
Update 2026-12-25: STOCKTAKE, SilentGuard, AI Guardrail Survival, Context Codec and eleven more read for WD and CM; see noticing-vs-acting-and-rule-distortion-wd-cm.md (seeing a problem and going on is published for frontier models; kept text is not a kept rule is published for one compaction).
Update 2026-12-25 (second batch): 19 more for WD and CM (form of a self-check, learned contracts for tool replies, unsupported policy in summaries); see self-check-form-and-readback-wd-cm.md.
