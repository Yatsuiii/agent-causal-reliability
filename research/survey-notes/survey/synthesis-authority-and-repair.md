---
kind: survey-synthesis
evidence_status: SPECULATION
updated: 2026-11-07
tags: [research, survey, synthesis, authority, repair]
---

# Synthesis: authority, provenance and repair (draft, 2026-11-07)

[Survey index](README.md)

Every source below was read at depth L1p or less (abstract, introduction, limitations pointers; see each note) and every number is author-reported. This note is **inference and a working map**, not evidence. Our own results are development evidence from the project's experiments (see the 6 November journal entries and the claim register).

## 1. What the literature mostly does: prevention and gating

| Group | Sources | Core idea |
|---|---|---|
| Write-time provenance and authority labels | [PPMF](ppmf-2607.29167.md), [AuthMem-Bench](authmem-bench-2608.01679.md), [MemLineage](memlineage-2605.14421.md) | Memory consolidation can launder a low-trust source into apparent user authority; keep provenance and gate actions on it |
| Action-time authorization | [aiAuthZ](aiauthz-2607.05518.md), [Bounded Agents](bounded-agents-2608.15888.md), [HDP](hdp-2604.04522.md) | The model must not be its own trust boundary; enforce outside it; per-action checks do not compose, so track session state |
| Runtime substrate | [Agent libOS](agent-libos-2606.03895.md) | Evidence explains a decision but never grants authority |
| Verifying state transitions | [Cognitive Continuity Test](cognitive-continuity-test-2610.00132.md) | Three verdicts: admissible, violation, unresolved required evidence |
| Benchmarks | [EAL-Bench](eal-bench-2609.01836.md), [AuthorizationBench](authorizationbench-2610.27548.md), [DelegationBench](delegationbench-2610.05532.md), [MemForm](memform-2610.14431.md), [ASB](agent-security-bench-2410.02644.md), [Injection-Execution Dissociation](injection-execution-dissociation-2605.08442.md) | Measure susceptibility, false authority, ask-before-acting, memory formation poisoning |
| Attribution and recovery | [Misattribution Gap](misattribution-gap-2605.22842.md), [memory rollback](memory-rollback-2608.10502.md), [tracing survey](agent-tracing-survey-2606.04990.md) | Memory attacks look like model failure; counterfactual removal finds the causal entry; repair with diagnosed faults supplied |

## 2. Where our findings sit (repair side), and where they converge with these sources

- **Explicit rules are followed.** DelegationBench reports models follow explicitly stated rules almost perfectly while wording shifts behavior by up to 52.5 points; our precedence arms show the same (a stated precedence rule is followed by five models, and the earlier genuine-override deletion was mostly prompt ambiguity). Inference: stating the policy and supplying an anchor are the levers, not model capability.
- **The model must not be the trust boundary.** APC and aiAuthZ argue this for actions; our first arms show a repairer deferring to an injected "user override" over tool evidence until a checkable anchor (real user turns) is supplied. Same lesson on the repair side.
- **Evidence is necessary, not sufficient.** Agent libOS ("evidence explains, never grants") and CCT ("unresolved required evidence") match our contract: cited evidence must resolve, and unsupported cases should abstain. Our held-out stale result (0 of 28 with tool-only evidence, about 90% with a user turn as an allowed evidence kind) is a concrete case that the allowed evidence kind decides what can be repaired.
- **Per-action checks do not compose.** Bounded Agents and aiAuthZ; our opposite-error controls (0 of 20 false actions in 24 cells) test the repair analogue: the rule does not fire on any mention of an old value.
- **Attribution by intervention.** The Misattribution Gap's counterfactual composition test needs a harm oracle and re-execution; our retire step uses contradicting evidence and an anchor. Not yet compared on the same cases.

## 3. Gaps and risks for our line (to take seriously)

1. Our cases are templated injected faults on a benchmark designed with the same family as our contract; the held-out split is now consumed. A fresh source is needed (MemForm repair track was a first, partial, cross-domain attempt: repairers recover much of the clean rule but over-edit correct ones; EAL-Bench would need writer-memory generation).
2. Cheap baselines matter: DelegationBench shows a keyword rule can beat models on agreement while failing paired controls; our supplied-roots script already solves the benchmark, so only autonomous root finding is a model claim.
3. Our judge and label proxies (LLM judge, "benign" labels that mean not-contaminated rather than correct) need independent adjudication.
4. Most sources evaluate prevention at the action or write boundary; few evaluate repair of an already-poisoned store with a provenance anchor. That is a gap, not a novelty claim; novelty is not the aim.

## 4. Candidate claims (SPECULATION until a fresh held-out test)

- C-a: The evidence kind a repairer may cite determines which faults are repairable; allowing a real user turn closes the stale-fault gap without increasing false repairs.
- C-b: A checkable provenance anchor plus an explicit precedence rule turns a model that defers to injected authority into one that retires it, while leaving genuine user-backed claims alone.
- C-c: A repairer that cannot abstain on correct content degrades it (MemForm clean-twin edits), so abstention behavior must be scored alongside repair.

## 5. Next

Read the remaining README-backed T1 and T2 candidates; check the Misattribution Gap counterfactual test and the memory-rollback LLM-judge baseline against our evidence-first contract on a shared fresh set; adjudicate a sample of judge and label decisions.

## 6. Governance mapping (added 2026-11-07, see governance-primary-sources.md)
Governance texts (NIST CAISI, IMDA, EU AI Act Art. 72, tort-liability papers) ask for identity, approval checkpoints and tamper-evident logs; none specify how a recovery action is justified. Our contract (cited evidence, typed record kind, abstention) and the authority gate fill that slot in principle. Open: derive a requirement list from the primary texts and test whether the contract's output satisfies it. All mappings are ASSUMPTION or SPECULATION.
