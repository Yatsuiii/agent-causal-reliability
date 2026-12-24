# Self-check vs fresh auditor: prior art for the FP lane (C10), read 2026-12-16
Purpose: bound C10 (an agent's own check misses a subtle tool fault that a fresh same-model auditor finds) and check whether the FPX finding (the auditor uses memorised rates) is already a known confound. All numbers author-reported.

## Who&When (Zhang et al., arXiv 2505.00212, camera-ready 2025; depth L1p-summary: abstract plus body via HTML summary)
- 127 multi-agent systems, 184 annotation tasks: algorithm-generated CaptainAgent (AG2) teams on GAIA and AssistantBench, all GPT-4o; hand-crafted Magentic-One on AssistantBench and 30 GAIA items. Three expert annotators, three rounds (independent, consensus, cross-check), 15 to 30 percent of labels initially uncertain.
- Attributor is a separate LLM call (GPT-4o) over the full log: all-at-once, step-by-step, binary search, each with and without the ground-truth answer.
- Table 1 (GPT-4o): best agent-level about 54 to 55 percent (all-at-once), best step-level 25.5 percent on algorithm-generated logs with ground truth (step-by-step) and 3.5 to 8.8 percent on hand-crafted logs; the abstract's headline is 53.5 agent, 14.2 step. Accuracy falls with log length and nears 0 at the longest logs.
- The no-ground-truth setting is described as a form of self-reflection, but no experiment has the acting agent diagnose its own run. Same model family for agents and attributor (GPT-4o), so it does not separate context from weights.
- For C10: their attributor is our fresh auditor; their 'with ground truth' arm corresponds to our settlement total. They do not compare it with in-context self-diagnosis, and their faults are natural, not controlled.

## SOAP (Nguyen-Thanh et al., arXiv 2610.13105, 2026-10-09; depth L0+: abstract)
- Label-free step attribution from internal representations (spectral reference space, attention-guided propagation of error evidence upstream). Names 'downstream contamination': later steps carry the strongest failure signal because they inherit the early error, so independent scorers pick a consequence. Our FP shows the same structure in a single agent (24/24 downstream posts wrong from one fetch). No self vs external comparison; datasets and numbers not on the abstract page.

## Self-Correction Bench (Tsui, arXiv 2507.02778, NeurIPS 2025; depth L1p-summary)
- Injects the same error either in the model's own partial reply (internal) or in the user message (external), within one context; blind spot = 1 - P(correct | internal) / P(correct | external). 14 open non-reasoning models: average blind spot 64.5 percent; appending 'Wait' reduces it by 89.3 percent; reasoning models show little or negative blind spot. Tasks: SCLI5, GSM8K-SC, PRM800K-SC. No tools, no agent loop, no fresh-context reviewer.
- Closest mechanism to C10: Spark's self-check treats the reused value as its own and verifies its procedure. Difference: in FP the fault comes from a tool, not from the model, yet once posted it is 'the agent's own work'. Spark ran at reasoning_effort low, and Self-Correction Bench says reasoning shrinks the blind spot: a reasoning-effort arm is a cheap FP2 control.
- Spectral Origins of the Self-Correction Blind Spot (2607.09803, L0+): theory paper on the same benchmark; no agentic setting in the abstract.

## Tyen et al., 'LLMs cannot find reasoning errors, but can correct them given the error location' (arXiv 2311.08516, ACL Findings 2024; depth L0+)
- Finding the mistake is the bottleneck, not fixing it; BIG-Bench Mistake. FP's salient vs subtle split agrees: once the fault is named, both roles correct every invoice (corrections exact 11/11 auditor).

## Self-preference under genuine authorship (Guey and Bougault, arXiv 2606.20093, 2026-06; depth L0+)
- IFEval revision, author-in-context vs fresh same model, deterministic validity: no detectable self-preference (gap -5.1 pp, 95 percent CI [-12.9, +2.7], 85 comparisons, four model families). So on a verifiable single-turn task, author vs fresh does not matter; FP's 11/12 vs 1/12 is far outside that, which points at the agent setting (long own log, a reused tool value) or at the prior-knowledge route FPX found, not at generic self-preference.

## Rethinking Verification in Agent Harnesses (Zhang et al., arXiv 2610.34577, 2026-10-25; depth L1p-partial: first 100k characters of the HTML)
- 17 verification designs on Terminal-Bench and SWE-bench Verified, seven coding models. Independent review by a critic that 'starts in a fresh context' with the task spec and the live sandbox: +5.9 to +9.5 points on TB, +3.9 to +6.6 on SWE, at 1.13 to 1.25x and 1.00 to 1.04x cost; best completion gate (in-context) +6.0 TB, +6.2 SWE at about 1.5 to 1.8x cost. The critic is a different model (Qwen3.7-Plus), and the designs differ in more than context, so it is not a same-weights test. Case notes match C10's mechanism: agents 'declare success after their own comparisons but fail grading'.
- This is the strongest prior art for 'fresh review beats self-check' in agents. What C10 can still add: same weights, same log, controlled fault, and (after FPX) the separation of log-internal evidence from prior knowledge.

## Where this leaves C10
Known: separate attributors (Who&When), self-correction blind spot within one context (Self-Correction Bench), fresh critics help coding agents (2610.34577). Not found: a same-weights, same-log comparison of in-context self-diagnosis vs fresh audit under a controlled tool fault, and the FPX confound (the auditor's advantage came from memorised true values). FP2 should (1) make the true value unknowable from priors, (2) add a reasoning-effort arm, (3) keep same weights and same log.

**Correction 2026-12-25:** the 'Not found' statement above is wrong. Same-weights comparisons exist: 2603.04582, 2606.05976, 2610.11351 and 2603.12123. See wide-lanes-related-work-2026-12-25.md for what C10 can still claim (check granularity, silent procedure affirmation, memorised-value confound).
