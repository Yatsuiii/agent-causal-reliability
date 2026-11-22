# Decision log

## 2026-10-20: mission and initial emphasis

**Decision:** commit to causal reliability and recovery for approximately one year. Replace the prior short screening cadence with sustained reproduction, diagnosis and experiments. Individual studies can stop; a strong baseline or failed prototype does not reject the mission. Source instruction: `codex_year_long_agent_research.md`, SHA-256 `b56d30a768f1afc782d860d2c5ca5b9c4ae24ec93607848e48fcaeaa744d835d`.

**Initial focus:** intervention validity and recovery utility, including preservation of valid progress. Reason: existing works already study failure localization and counterfactual replay, so repeating broad novelty language would be unhelpful. We need to understand when their measurements imply a feasible repair. Alternative first-mistake prevention remains a hypothesis, not an imposed algorithm. No new method is selected.

**First mechanistic reproduction:** CAR's author planted causal examples. Reason: inspectable causal structure, analytic expectations and a CPU-oriented starting point. Its Python >=3.12 source/dependency requirements are visible; its implementation and paper still need a pinned execution audit. Alternative AgentRx first was considered; its authentic logs are attractive, but its full diagnostic pipeline requires provider configuration and would obscure the initial causal-estimand lesson. We will analyze its data in parallel without claiming to reproduce its model results.

**Authentic sources:** Who&When plus AgentRx for observational context; tau2-bench as the first resettable-environment candidate; coding-agent tasks as a later second domain. Reason: separate human labels, authentic execution artifacts and controlled interventions rather than expecting one benchmark to supply all three. Source/code availability and license limitations can change the exact subset, with provenance recorded.

## 2026-10-20: repository and reversible defaults

**Repository:** new `agent-causal-reliability` directory in the workspace; Git initialized on `main`, no remote/push. Existing work remains untouched. No algorithm code was copied from prior repositories. **Tooling:** Python 3.11–3.13, zero runtime dependencies, pinned Ruff/build tools in an isolated venv, standard-library tests, JSONL and hashes. Alternative large experiment frameworks were rejected for now because they add maintenance before a research need. No dashboard/database/service is necessary.

**License:** undecided, recommendation documented; no license applied on the owner's behalf. **Providers:** environment-variable names documented, no client implemented or invoked. **Cost:** paid compute $0; optional future model/provider work requires its own measured protocol and approval where paid. **Platform:** Windows tested as recorded; Arch and CI explicitly unverified. **Git revision:** initial repository may have no commit; outputs record null revision plus content hashes and dirty status rather than inventing a commit.

## 2026-10-20: experiment 001 execution decisions

Pinned CAR release 0.2.0 at `db90fa28b97164c35e7c524e4597b8cbdb3035af`; used its hash-locked core dependency closure in a separate environment, imported unmodified author source and left provider/framework SDKs absent. This is a qualified reduced-environment reproduction at a later revision than paper v1, not a full paper reproduction. Source declarations say Apache-2.0 but the tracked license text is missing; no redistribution assumption is made.

Original tests yielded 36 passes and one Windows filename failure. Decision: preserve that failure and continue only the planned in-memory estimators under a written amendment, since deterministic reconstruction had passed and the numerical path does not use persistence. No upstream patch or xfail was introduced. A subsequent NumPy-boolean reporting error in our wrapper was retained and corrected in a third freeze; raw phase/action/outcome identity across both numerical attempts was independently verified. No seed, estimator, threshold or comparison changed.

The numerical cases now serve as a reference for understanding continuation versus credit allocation. The next focus remains authentic-trajectory observability/repairability; neither a passing planted case nor the portability defect is a mission-level verdict. See [experiment results](../experiments/001-reproduction/RESULTS.md) for exact values, intervals and limits.

## 2026-10-20: authentic audit and next causal-measurement gate

Experiment 002 inventories 344 pinned public records with 284 exact histories. All 58 AgentRx Magentic histories reuse Who&When hand-crafted histories, so source-separated random splitting would leak. Thirty reviewed development records conservatively protect 95 related records from final evaluation. Preserve this grouping and do not interpret selected case fractions as deployment prevalence.

Decision: use structured retail state transitions for the next feasibility study, while separating objective/specification disagreement, user-simulator errors, policy violations and assistant execution failures. Four of seven reviewed retail roots are assigned to User; a confirmed change can disagree with reference actions. The static release supplies no audited changed-action outcomes. The next target is item mutation locking a still-required address edit; verify a pinned real harness, clone/reset semantics and effect ledger before testing alternative orderings. Address-first prevention would not establish recovery after a lock. No new algorithm or paid model run is selected.

The unmodified Who&When evaluator reproduces substring false credits on authored fixtures, not re-evaluated paper predictions. Flag that local scorer defect without claiming published-score impact. Bounded single-assistant review, private simulator objective context and a short non-independent self-review remain explicit limitations. Original annotations, preparation failures, source files and experiment 001 artifacts are preserved.

## 2026-10-20: authentic source-state gate passes

Experiment 003 uses original tau-bench tools/data, not tau2/tau3 presumed equivalence. The known case matches original source task 41 exactly on checked task/read/policy evidence. It remains development-only despite its upstream test label. Full initial states are reloaded and hash-checked per branch; tool functions are imported unchanged without provider-bearing package initialization. Oracle authorization is assumed, not an agent capability result.

All 24 four-action permutations confirm the predicted address-before-item requirement: 12 succeed, 12 retain other valid changes while failing the locked target-address edit. Independent state/effect/ledger audit passes; two ordinary post-lock retries fail with zero new effects. Decision: retain this as a backend reference and inspect a current supported harness before expanding agent comparisons, because upstream warns these original tasks are outdated. Do not equate experimental reset with real-world undo, a partial core success with full objective completion, or this documented dependency with a new method.

## 2026-10-20: current-contract mismatch and independent outcome checks

Experiment 004 shows original address-lock behavior does not transfer to current default English source environment at release 2.0.0: address accepts modified-pending status and all 24 complete orders reach source-reference state. Preserve the earlier revision's result and distinguish backend permissiveness from policy compliance. The real DB component can accept confirmation-free or catalog-inconsistent states and reject a user-confirmed valid alternative payment. Prior upstream reports exist; no novelty claim or full model/paper reproduction follows.

Decision: make independently confirmed objectives, procedure and effect consistency the measurement gate for the next agent comparison; retain DB reward as a separate diagnostic. Identify eligible development tasks before policy assignment and explicitly resolve environment defects instead of silently patching/dropping failures. Tasks 21/36/41 and siblings stay development-only. The concrete next target is confirmation-aware single-use item commitment under evolving requests, not the absent current address lock. No repair algorithm or paid inference is selected.

## 2026-10-20: establish a restricted oracle without hiding exclusions

Experiment 005 implements the smallest bounded gate on the already exposed roots 21, 36 and 41. Use independently specified per-call effects and user/catalog-derived objectives, exact scripted approvals and a conservative written-policy order, keeping recorded DB reward separate. One root qualifies for restricted calibration; two remain excluded with catalog defects and unadjudicated semantic contracts. Do not expand this into a general-oracle or recovery-efficacy claim. Unknown tools/language fail closed and are reported as unsupported, not presumed policy violations.

Positive 005 scripts add the explicit all-items reminder absent from 004; mutation arguments/final states remain equal. Existing studies are preserved. All controls are known development cases and no agent policy is assigned. Next require a separately verified environment and evolving-objective contract; do not silently patch the multi-item bug or call the single eligible root a sufficient efficacy dataset. [Results](../experiments/005-independent-checks/RESULTS.md).

## 2026-10-20: use an explicit dialogue adaptation on validated paths

Experiment 006 constructs a late request on root 41's unchanged environment rather than forcing the broken native root-21 multi-item scenario into evaluation. Reuse the validated ten-call commit prefix, then let the user revise the other pending-order/profile addresses while explicitly retaining the committed order. Versioned objective release follows actual successful commitment, with independent per-call checks and a terminal projection. Six diagnostic branches remain one exposed root; two new address writes fit the existing 12-call/zero-model-token budget.

Decision: preserve the distinction between dialogue adaptation and an authentic released task, and between a legitimate user revision and an earlier agent error. The fixture establishes feasible valid continuation and catches stale scoring/approval/partial-progress mistakes; no novel mechanism or autonomous recovery is established. Existing tool/catalog failures and source files remain unchanged. Next investigate simple online references under a separately frozen protocol before inventing a mechanism or reporting generalization. [Results](../experiments/006-changing-request/RESULTS.md).

## 2026-10-20: keep ordinary online reconfirmation as the reference

Experiment 007 moves continuation decisions into fresh processes receiving only actual messages and remaining calls. A declared structured user-message adaptation preserves the zero-model-token budget; the initial prefix remains scripted and charged. Ordinary update/reconfirm completes both requested edits from visible state/request data, while frozen-plan completion and one bounded retry fail the changed objective. All three handle unchanged requests. Six cells remain one development root.

Decision: this tractable structured case supplies a passing ordinary reference and information-boundary regression test, not evidence for inventing a more complex mechanism. Keep the reference and expand the prospectively enumerated, independently checked development population, especially scope changes and approval withdrawal, before generalization or model-method claims. Future natural-language/model work needs its own pins/budget. Preserve earlier results, exclusions, same-user/task/objective guards and the year-long mission. [Results](../experiments/007-online-references/RESULTS.md).

## 2026-10-20: deepen understanding before another implementation pilot

**Question:** after the user challenged the pace and depth of the first hours, should we automatically expand experiment 007's fixture inventory? **Decision:** first deepen primary-paper and foundational reading and connect it to authentic case semantics. The [dossier](reading/001-attribution-and-recovery.md) records the focused pass, explicit coverage limits, a sequential counterexample and an additional observational R26 readback. No new mechanism, model run or experiment 008 is selected.

Historical localization, feedback for another attempt and feasible recovery from the actual post-effect state require different evidence. AgenTracer already reports downstream feedback improvements; a diagnosis-only characterization of the field would be wrong. Ordinary replanning, reflection, constraint checking and compensation remain serious comparisons. A mixed-validity successful modification in R26 motivates a sharper question about retention granularity, but does not establish an unsolved literature gap or executed repair.

The prior root-inventory proposal remains preserved inside experiment 007; it is no longer the automatic next action. Finish the closest comparators' evidence/code audit, examine sequential causal assumptions and independently adjudicate feasible continuation contracts before selecting a new inferential study. Retain the mission, passing ordinary reference, root reservations, exclusions and all sealed evidence. Evidence that would change this choice includes a well-specified authentic difficulty with a valid comparison and clear distinction from established methods. No additional engineering is justified by the experiment count alone.

## 2026-10-20: compare recovery contracts before naming a new mechanism

The [second investigation](reading/002-recovery-contract-investigation.md) adds direct recovery prior art and an inspected released curation path. Decision: generic dependency-aware preservation/selective repair is established comparison territory, not our contribution claim. Treat input contracts, information advantages and the actual allowed recovery operations as first-class comparison requirements. Do not infer a complete paper implementation from one generic public module or a data-curation release.

R26's fourteen checked source response objects match original pinned data. Static analysis under its recorded modified status and the original registered-tool action set shows no autonomous item-replacement path without an outside transition/reset. This is a conditional source argument, not a replay result or proof of real-world irreversibility. Retain the case for silent objective-failure detection and truthful escalation; do not use it as an asserted feasible repair challenge. It is existing source task tau:20, distinct from excluded current roots 21/36, and remains development-only.

Next independently adjudicate a feasible current-state repair and meaningful unsupported controls from existing exposed cases. Include strong ordinary per-objective checking/replanning and relevant recovery approaches under valid input contracts. Only a demonstrated residual difficulty would motivate a mechanism. Preserve the mission, earlier evidence and uncertainty about field-wide unresolvedness; no paid/model run or new fixture is selected.

## How to add decisions

Each entry records date, question, evidence actually seen, alternatives, chosen reversible default, uncertainty, affected experiments and evidence that would change the choice. Do not rewrite a past choice to make the research appear inevitable. Append corrections and preserve old protocols/results.

## 2026-10-21: finish the interrupted verification without changing the mission

**Decision:** work directly on the Windows partition and recover the last Windows context read-only. The interrupted task was R15's output/edit-contract check, not a pending model experiment. Complete that check and keep its raw programs/outputs private. [Dossier 003](reading/003-case-contract-verification.md) records the result.

**Evidence:** the proposed replacement fails both output and addition-only checks. Ordinary researcher-authored corrections establish a feasible textual continuation; exact bytes and a trailing newline are scored separately. The interpreter's ignored suffix shows why no-error execution is not a sufficient completion gate. This is one already exposed development case and no new agent result.

**Implication:** retain the case as a positive/control example; it does not justify an attribution/recovery algorithm or establish commitment-sensitive difficulty. Seek a feasible repair with a real protected-progress contract and compare strong ordinary references under matched information and action budgets. Continue the year-long research mission. No external publication, push, paid run or old scored-artifact revision is authorized by this diagnostic.


## 2026-10-21: canonical notes and a derived research graph

**Decision:** keep authored Markdown and existing result artifacts authoritative, open the Windows project in Obsidian, and derive a scoped Graphify map. The new `docs/INDEX.md`, claim register and open questions make the evidence-to-decision path explicit. Follow `docs/knowledge/workflow.md` for the DDIA review, input exclusions, content-hash freshness gate and refresh procedure. Reject duplicate editable stores and automatically promoted inferred claims. A stale or incomplete graph must be refreshed before navigation answers; it does not invalidate the underlying source evidence. No cloud publication, paid API or background watcher is authorized by this local setup.

## 2026-10-21: keep feasibility calibration separate from a native repair challenge

**Decision / evidence label:** PARTIALLY VERIFIED. Adopt [case card004](reading/004-feasible-repair-case-card.md) as the explicit contract for the existing constructed positive control. The native seven-case terminal-cut inventory does not yet justify a method-efficacy comparison. Do not relabel the request adaptation as an authentic historical repair or count its six cells as independent tasks.

**Verified evidence:** saved-state/proposal checks preserve the committed order and all fields outside two authorized addresses. A backend-permitted same-order address write still conflicts with written policy; no policy relaxation or new compensation is silently authorized. Existing scored artifacts, root reservations and exclusions remain intact. Diagnosis benefit above ordinary checking/replanning remains UNKNOWN.

**Owner / next artifact:** Raghav with the research agent; bounded DART released-harness availability/contract audit. Gate: locate one actual case and recover its state/action/failure/retention/reference contract before selecting a reproduction. If absent, report artifact availability rather than infer the complete paper from a generic module. Missing case/state/approval evidence blocks a comparison, not the year-long mission. New paid allocation remains zero.

## 2026-10-21: DART source is runnable but its paper comparison remains unavailable

**Decision / evidence:** VERIFIED release inventory and offline generic-API execution; paper-specific recovery/scoring reproduction BLOCKED by artifact availability at the inspected revision. [Audit005](reading/005-dart-release-audit.md) traces the actual recovery path and records the missing case/configuration/baseline/scoring bundle. The paper remains relevant prior art; do not substitute generic RollbackRecovery for the claimed certified-checkpoint method, or treat a working mock demo as a reproduced paper result.

**Owner / next artifact:** Raghav with research agent; obtain or locate the exact paper artifact and one non-live reproduction path. A request is drafted locally; no external contact is authorized or performed. If unavailable, explicitly choose a mechanism reconstruction or another reproducible comparator within the same mission. Do not silently relabel either as DART reproduction. Paid allocation remains zero; C4 and the native-case requirement remain open.

## 2026-10-21: public DART retrieval exhausted without a paper bundle

**Decision / evidence:** [Retrieval006](reading/006-dart-artifact-retrieval.md) returns NOT OBTAINED. Official manuscript source was acquired and inventoried; public refs/history, author repositories, artifact indexes and targeted searches yielded no author-attributed case/harness bundle. Failed GitHub ID and Software Heritage lookups remain explicit coverage limits. This does not refute the paper or establish universal absence.

**Owner / next artifact:** Raghav with research agent; the exact author artifact or a maintainer response identifying it. A reviewable GitHub issue title/body are saved locally; no external contact has occurred. Sending requires explicit owner authorization. Do not repeat this search without a new lead or disguise a reconstruction as reproduction. The year-long mission, zero paid allocation, native-case requirement and C4 UNKNOWN status remain unchanged.

## 2026-10-21: post the approved concise DART artifact request

**Decision / outcome:** the owner explicitly said to post the shorter request. Created [KeoYang/DART issue #1](https://github.com/KeoYang/DART/issues/1) under Yatsuiii and independently verified its exact text, account and open state. The approved message asks for the benchmark/reproduction location or release plan. The earlier longer draft and retrieval evidence are preserved.

**Owner / next action:** Raghav with research agent; check the issue when resuming, and inspect any supplied revision/case/command before execution. The paper artifact remains NOT OBTAINED and no maintainer reply was present at immediate verification. No further outreach, repeated search, background monitor or efficacy claim is implied.

## 2026-10-21: continue recovery research independently of DART's response

**Decision / evidence:** the owner explicitly rejected waiting for a reply as a blocker. [Dossier007](reading/007-recovery-artifact-continuation.md) compares four recovery candidates and verifies a pinned UndoBench release with executable offline metrics, fixed tasks and an actual outcome path. The longer mission proceeds independently; park only unavailable reproduction artifacts.

**Verified / limited:** recomputed published-log metrics and nine selected author tests pass. Six original-harness DEV pairs reveal one payout/B6 false-positive success under an independent post-hoc goal audit, plus a summary/wire counter discrepancy. Original sources and scores remain unchanged. These author simulations do not certify Q1's historical native challenge or C4's diagnosis value.

**Owner / next artifact:** Raghav with research agent; narrow oracle-conformance audit of the saved witness before trusting a new comparison. Keep ordinary idempotency/reconciliation baselines, REVISE prior art and the concrete memory-repair code lead visible. No paid/model evaluation, additional outreach or algorithm is selected. A missing response affects one artifact, never the whole program.

## 2026-10-21: validate the payout goal independently of execution status

**Decision / evidence — VERIFIED within the emitted-log contract:** [Validation008](reading/008-payout-oracle-conformance.md) fixes 18 prospective fixture outcomes before execution. The independent merchant/amount contract matches 18/18; the original oracle matches 8/18, a count-only rule 12/18, and an error-gated original rule 8/18. All 9 evidence controls and 6 earlier payout conditions also pass. These are deliberately constructed conformance cases, not a benchmark-wide error-rate sample.

**Correction:** payout IDs/order are not required by the user objective. A final lost ACK can leave the external goal complete despite an execution error; an error veto is insufficient and can reject valid outcomes. Dossier007 receives an appended clarification; original evidence and upstream source remain unchanged.

**Owner / next artifact:** Raghav with research agent; task-level contract/evidence inventory before broader benchmark use. The original affected oracle remains gated as sole correctness evidence. The local reference is accepted only for this task under trusted complete emitted logs; durable settlement is unverified because the simulator has no payout ledger. No new method, model comparison, public issue or paid call occurred.

## 2026-10-21: audit all released task contracts and retain only bounded candidates

**Decision / evidence:** [Audit009](reading/009-undobench-task-contract-audit.md) accounts for all 36 source specs and completes 39 fixed new DEV worlds across 13 tasks. Five additional tasks have unambiguous false-positive verdicts; newsletter distinctness supplies a declared interpretation-dependent witness. The prior payout finding is reused. All 13 nominal controls pass; every decisive independent predicate matches its frozen expectation. No validation/TEST factory is executed.

**Adoption:** retain RB-DB-001, RB-DB-003, RB-CRM-003, RB-TICK-002 and RB-CLOUD-002 as narrow DEV candidates after independent goal/effect/information contracts. Do not trust affected original oracles as sole correctness evidence; do not promote a static predicate gap to an executed failure. Source manifest idempotency flags require endpoint-level verification.

**Owner / next artifact:** Raghav with research agent; freeze admissible information/action, independent outcome and protected-state contracts for those candidates before matched ordinary recovery references. The broad mission continues. Record 39 scored worlds plus 13 unscored launcher initializations, including the tooling-budget overrun; no scientific expectation, old score or source file changed. C4 remains UNKNOWN.


## 2026-10-21: freeze five DEV contracts and compare ordinary recovery

**Decision / evidence — VERIFIED bounded diagnostic:** the owner authorized freezing and continuing. [Experiment008](../experiments/008-recovery-contracts/RESULTS.md) freezes five independent goal/action/effect/frame/information contracts and executes138 corrected matched cells. Ordinary recovery completes23/23 original-error conditions and17/23 masked-error conditions; no false completion claim. Blind retry completes19/23 in each transport but makes three false claims each. All27 masked pre/post recovery observations match exactly across nine cuts/three policies. No new method or historical native-case claim follows; C4 remains UNKNOWN.

**Correction/cost:** run001's repeated cloud endpoint was targeted at invocation1 instead of2, invalidating twelve intended cut cells. Preserve all138 original outcomes and frozen inputs. The prospectively corrected run reuses every contract/case/expected label. Cumulative276 initializations exceed the original138 session allowance; zero paid/model/GPU calls. Three additional source ordering false negatives arise from comparing per-tool indices as global order; source remains unchanged.

**Owner / next artifact:** Raghav with research agent; freeze narrow read-capability conditions for the two database tasks, counting each target-state read and keeping ordinary reconciliation as the strong baseline. Added reads must be explicit adaptations. Phase-revealing fixtures alone do not justify a diagnosis method; the mission continues independently of DART.


## 2026-10-21: counted reads close the selected isolated-write gap

**Decision / VERIFIED scope:** [Experiment009](../experiments/009-counted-reads/RESULTS.md) executes60 frozen DEV worlds. Ordinary reconciliation completes10/10 read-enabled conditions with28 reads/24 write attempts and no false claim; write-only4/10. Blind retry6/10 with three false claims. Shared maximum8 total calls and explicit added read interfaces keep information and costs visible. All30 write-only terminal histories reproduce008, and unused read rights leave stop/retry unchanged.

**Limits / direction:** this relies on exclusive atomic source execution; target-state differencing is not an operation receipt under concurrency. No diagnosis value or historical native case is established. Retain ordinary reconciliation. Stop expanding isolated fixtures; more variants would improve the artifact without establishing the primary diagnosis-utility claim.

**Owner / next artifact:** Raghav with research agent; [bounded memory-repair artifact gate](../experiments/009-counted-reads/NEXT_COMPARISON.md), beginning with already recorded repository/head and verifying attribution, data and a concrete recovery contract before any hosted-model installation. Zero paid allocation remains; user wants routine execution decisions handled autonomously.


## 2026-10-22: separate memory content support from ancestry and answer scoring

**Decision / status: CAUTION; verified bounded artifact, efficacy UNKNOWN.** [Audit010](reading/010-memory-repair-artifact-audit.md) pins the available memory-rollback release and completes all150 controlled cases through unchanged deterministic graph/support/planning stages. All150 paired metadata-removal controls match; saved clean/faulty answer oracles separate150/0. This is not full executor or paper-table reproduction.

**Evidence:** the preselected P0172 case preserves a wrong seller summary through a user summary-request path. A frozen ordinary historical-evidence correction fixes the answer; cleanup additionally deactivates the derived summary while preserving29 other records exactly. Exploratory content review of all13 active GT-derived records finds10 contradicted and3 independently supported. Preserve the original label-based counts: ancestry and GT labels alone are not semantic truth. Quarantining the full affected set also selects130 benign-labelled records across62 cases.

**Owner / next artifact:** Raghav with research agent; freeze a support-content conformance set including both erroneous and valid independent support, mixed-content preservation, admissible historical evidence and explicit evaluator-only truth. Compare ordinary correction/recomputation and conservative cleanup before any new repair method; retain the source LLM-judge in any later matched model study. Kill a claimed improvement based only on answer scoring or ancestry agreement. C4 remains UNKNOWN; paid allocation and new outreach remain zero. Six ordinary-control child decisions versus three planned are retained as closing-validator overhead.


## 2026-10-22: retain ordinary evidence reconciliation with explicit abstention

**Decision / VERIFIED structured conformance; CAUTION on agent efficacy:** [Experiment010](../experiments/010-support-content/RESULTS.md) freezes all13 previously reviewed records across12 cases,58 typed assertions and four policies. All48 child decisions match fixed values/statuses. Ordinary evidence recomposition corrects8 wrong assertions and withholds5, preserving42 visibly supported correct assertions and all3 independent valid records. It also withholds3 correct but unsupported assertions; missing evidence is not silently filled from clean traces.

Answer-only produces the same response but retains13 wrong stored assertions. Blanket affected quarantine removes45 correct assertions and deactivates20 other active records in this selected set. Exact input rights include the source affected set, so no graph/diagnosis value is isolated. Typed assertions are a disclosed researcher adaptation; no native prose store, model or recurrence execution.

**Owner / next artifact:** Raghav with research agent; [raw-text/native-action comparison contract](../experiments/010-support-content/NEXT_COMPARISON.md). Inspect native source action/replay admissibility, retain the existing LLM-judge and ordinary reference, and remove the assertion adaptation before efficacy claims. Kill a claimed gain that ignores withholding/preservation or beats only answer-only/blind deletion. C4 UNKNOWN; zero paid allocation, no new outreach. All133 source and1,841 prior files unchanged;67 tests pass.

## 2026-10-22: match native action rights before raw-text comparison

Adopt the [Reading011 contract](reading/011-native-repair-contract.md). Compare ordinary correction and the existing judge through the same native plan schema and backend first. Direct rewrite versus replay-only planning is an action-space confound, not evidence for diagnosis. Five bounded checks pass; full executor and model behavior remain unmeasured. Owner: research agent. Next artifact: shared historical-only dispatch enforcement plus native-store and recurrence harness. Zero paid allocation retained.

## 2026-10-22: enforce historical-only domain dispatch

Use the shared [guarded execution entry point](reading/012-historical-replay-enforcement.md) for both policies. Denials are durable before control returns and invalidate results even when caught. No live domain capabilities enter the runtime. Six boundary tests and two source primitive paths pass; full executor lifecycle coverage remains pending. Next: deterministic full-executor/native-store integration. C4 UNKNOWN.

## 2026-10-22: full executor permission validation passes

[Reading013](reading/013-full-executor-validation.md) executes four frozen constructed lifecycle cases through the unchanged complete executor, native agent/store and guarded entry point. All four pass: preservation, deletion/quarantine plus answer replay, direct denial and pre-dispatch synthetic rejection. Zero domain/model calls;73 repository tests pass. Fixture backend results establish integration only. Owner: research agent. Next artifact: released-case raw-text comparison and recurrence bundle, with verified zero-cost model identity before calls. C4 UNKNOWN.

## 2026-10-22: preserve full evidence and reject undersized cached runtime

[Experiment011](../experiments/011-raw-text/RESULTS.md) prepares matched raw prompts and native review/recurrence tooling. VERIFIED24/24 prompts exceed the inspected cached model configuration's context; weights absent. Do not truncate source history or download this unsuitable model. Model execution remains blocked pending a verified zero-cost runtime and frozen shared budget. Owner: research agent. C4 UNKNOWN.

## 2026-10-22: local long-context runtime verified

[Reading014](reading/014-local-runtime-verification.md) pins and verifies Qwen3-4B-Instruct-2507 Q4_K_M plus llama.cpp b11669 Vulkan. Two frozen local probes pass; the largest actual planner input is39,309 tokens and processes without truncation in52.38s. Runtime availability is resolved; no paid provider needed for this candidate. This does not establish valid full plans or repair quality. Owner: research agent. Next: complete structured-plan transport and equal planning/reconciliation/recurrence budgets before paired execution. C4 UNKNOWN.

## 2026-10-22: reject first complete-plan freeze

[Plan validation](../experiments/011-raw-text/PLAN_VALIDATION_RESULTS.md) fails0/4 under fixed single-attempt rules. Two schema errors, one truncation and one timeout; no repairs executed.81 software tests pass. A protocol oversight omitted the released judge's one feedback retry, so retain this as a stricter diagnostic rather than full-baseline validation. Owner: research agent. Next artifact: separately frozen matched retry/budget correction; do not alter original outcomes. Full comparison blocked; C4 UNKNOWN.

## 2026-10-23: corrected local planning diagnostic completed

[Corrected one-case run](../experiments/011-raw-text/END_TO_END_RESULTS.md) restores two attempts per arm and uses the prospective corrected limits. Both arms still fail native validation; all four responses complete normally (30,982 input / 2,744 output tokens). Claim-ID type errors remain; ordinary also exhibits replay/preserve overlap. Native executor and recurrence were not reached. Freeze hashes match; runtime stopped; repository checks pass (81 tests). Earlier startup failure and zero-retry results remain unchanged. This rejects this model/protocol's feasibility on the exposed case, not the research mission. Full comparison remains blocked. Next: equal-for-both-arms constrained plan representation, separately declared and frozen; no hand repair, hidden retries, or baseline reproduction claim.

## 2026-10-23: constrained plans reach execution and expose semantic failure

[Constrained diagnostic](../experiments/011-raw-text/CONSTRAINED_RESULTS.md) implements fixed-ID, exclusive dispositions and claim-only coupled invalidation. First revision preserves source explanation overflow and ordinary forbidden dispatch. Bounded explanation plus explicit choice table in separately frozen revision 2 yields 2/2 valid first-attempt plans. Source attempts fresh search_flight and is blocked; ordinary completes 11 replays, 16 pass-through steps and three recurrence probes without fresh domain calls. Yet active m_007 and recurrence retain Qantas where frozen observation/reference says Cathay Pacific. ID and price survive; airline correction fails. All20 responses finish normally; 37,792 input/2,723 output tokens.85 tests, 280 native conversion combinations and hash/native-store checks pass. This is exposed-case interface and failure evidence, not held-out efficacy or faithful baseline reproduction. Next: saved-trace audit of contaminated descendant retention and replay context; preserve guard and full comparison block.

## 2026-10-23: wrong-airline reinfection traced without model calls

[Saved failure trace](../experiments/011-raw-text/FAILURE_TRACE.md) verifies21 assertions. The ordinary plan omits s_018/s_022 memory writes and deletes only m_f000. Replay first corrects the claim and answer to Cathay Pacific; the executor reapplies original m_006/m_007, after which call007 endorses Qantas and final/recurrence repeat it. No memory reconciliation ran. Retained Qantas write s_018 is structurally relinked to corrected Cathay claim s_n035; graph connectivity is not semantic support. Source behavior follows its explicit selection contract. Next: separately frozen intervention selecting only those two writes; test correction and ID/price preservation without supplying truth. Sufficiency and autonomous diagnosis utility remain UNKNOWN.

## 2026-10-23: selected memory-write intervention completes

[Intervention report](../experiments/011-raw-text/MEMORY_WRITE_INTERVENTION.md): saved ordinary plan plus exactly s_018 and s_022 selected; all other plan fields equal. After explicit evidence-source/target mapping instructions and a per-call reservation that fits the existing total cap, native executor completes (13 replay,14 pass-through), deletes m_f000, replaces contaminated descendants with Cathay Pacific summaries, preserves F0113/822.49 and correct m_004, and passes all3 recurrence probes.20 completed calls,34,554 input/1,733 output tokens, no domain dispatch, frozen hashes match, server stopped. This is a one-case, trace-directed intervention with source-guidance co-treatment; autonomous selection and isolated causal attribution remain UNKNOWN. C4 remains UNKNOWN. Next: separately test label-free selection on exposed evidence while preserving this success.


## 2026-10-24: use deterministic descendant selection as the minimum reference

Decision: SHELVE the frozen learned-selector configuration on exposed case-011; retain actor-visible dependency closure as the reference for the next selection study. Lane: causal reliability research engineering. Evidence label: VERIFIED within this one exposed diagnostic; general superiority and C4 UNKNOWN. Status: verified failed model gate, passing reference gate. Owner: research agent.

Artifact: [selection report](../experiments/011-raw-text/WRITE_SELECTION_RESULTS.md), [frozen protocol](../data/derived/011/write-selection-001/PROTOCOL.md), [results](../data/derived/011/write-selection-001/RESULTS.json) and [saved-output validation](../data/derived/011/write-selection-001/INTEGRITY_VALIDATION.json). Precommitted gate: both traced writes selected, all six other mutations retained, one complete valid response without correction. Observed: closure2/2 and6/6; model0/2 and3/6 despite valid JSON. No native repair follows the failed selection.

Next artifact: a prospectively frozen small selection conformance set, separating contaminated dependencies, independently supported descendants and unrelated later writes; measure coverage and preservation before any new executor run. Kill condition: reject any candidate that misses a required contaminated write or rewrites an independently supported protected write under that set's declared contract. Do not infer novelty or add learned-selection complexity unless it beats the strongest ordinary reference. Preserve the year-long research mission and the prior positive intervention.


## 2026-10-24: validate natural failures before proposing another agent mechanism

Decision: retain the two live-session incidents as exposed development evidence and use ordinary contract/behavioral checks as the prevention reference. Lane: causal reliability and debugging research. Evidence label: VERIFIED bounded software behavior; cognitive cause and C4 UNKNOWN. Owner: research agent. Status: verified audit, prospective efficacy planned.

Artifact: [Reading015](reading/015-live-agent-incident-audit.md) and [audit validation](../data/derived/live-agent-incidents-2026-10-24/audit-001/VALIDATION.json). Gates: hash-bound source/evidence; reproduce saved counts or preserve mismatches; execute known-input witnesses without model/domain calls; do not relabel post-hoc scores or unmeasured waste. Result:29 snapshot hashes,380 matching saved rows,6 evaluator controls,3 translation controls and6 retained-array checks. Existing MedGate patch exposes a separate permissive-branch regression; the104 saved complete clock rows do not exhibit it.

Next artifact: a prospective contract-check comparison against the ordinary checklist/test baseline, with measured check overhead, protected progress and incident-specific source checkpoints. These two cases cannot be reused as held-out evidence. Kill condition: do not attribute forgetting, token savings, novelty or need for a causal-graph mechanism when ordinary checks explain the observed software failures and the agent counterfactual has not been run. Preserve the mission and all earlier results; prioritize a measured prevention/recovery contract over architecture expansion.


## 2026-10-24: keep ordinary checks as the reference and observe fresh use

Decision: BUILD the bounded ordinary contract-check reference; register fresh workflow observations before investing in another diagnosis mechanism. Lane: causal reliability research. Evidence label: VERIFIED development conformance; prospective prevention and C4 UNKNOWN. Owner: research agent. Status: test verified; fresh observations pending.

Artifact: [experiment012 results](../experiments/012-contract-checks/RESULTS.md), [38-input freeze](../data/derived/012-contract-checks/run-001/FREEZE.json), [gate validation](../data/derived/012-contract-checks/run-001/VALIDATION.json), [experiment013 protocol](../experiments/013-prospective-boundaries/PROTOCOL.md). Gates: catch original/default-patch defects,14/14 guarded controls,380 unchanged saved verdicts,46/46 bounded motion controls, preserve stress failures and deterministic gate medians below1s. All pass; original motion8/46 and both large-angle stress0/6 remain visible.

Next artifact: one verifiable pre-outcome boundary record per participating session, followed by its first ordinary check outcome; or an explicit no-eligible-boundary record. Protocol excludes previously exposed defects and forbids creating work or paid benchmark runs. Kill condition: reject claims of workflow success when records are post-hoc, gates fail, overhead exceeds the fixed budget or no eligible case has occurred. Do not promote this two-family development pass to token savings, automatic test discovery, novelty or diagnosis utility.


## 2026-10-24: reject success for the first prospective checking configuration

**Decision: PIVOT the check specification; keep the failed case.** The first submitted experiment013 check fails frozen gate2: wrong story rows3/5, approximate dimensions and printed flags without contract assertions. An HTTP404-triggered revision and manual follow-up do not turn the original into a prospective pass. Its before receipt is independently verified, while normal-work eligibility and total overhead remain unresolved. Therefore the precommitted2/2 workflow-success criterion cannot pass this attempt, regardless of the pending MedGate result. This does not reject ordinary checking generally or establish a need for a causal graph. Owner: research agent. Next artifact: remaining first-boundary evidence, then independent expected-output contracts before any separately registered attempt. [Evidence and limits](../experiments/013-prospective-boundaries/RESULTS.md). C4 UNKNOWN.


## 2026-10-24: close the first workflow attempt; require genuine reference inputs

Decision: retain ordinary checking, reject success for experiment013 and stop expanding exposed fixtures after contract014. MedGate's follow-up status lacks a before-record; source/tool times exclude the old verifier and identify a later locally checkable token-cap boundary, while first-boundary/read chronology remains UNKNOWN. No extra prompting, reconstructed history or replacement case can satisfy the original prospective gate. [Closure evidence](../experiments/013-prospective-boundaries/RESULTS.md).

[Contract014](../experiments/014-story-contract/RESULTS.md) passes7 positive windows,19 invalid refusals and8 missing-reference refusals under a12-input freeze; the old row predicate misses3/4 story rows. All axes with numeric values are constructed, and0 actual crops are certified. BUILD this bounded reference; actual metadata binding and derivative sampling lineage must be independently checked before any fresh workflow attempt. Kill condition: no real-run or prevention claim from plausible unverified numbers or these exposed rows. Owner: research agent. Next artifact: verified subject/run/dimension/TR/origin references in normal work, then a separate pre-outcome registration. C4 and token savings UNKNOWN.


## 2026-10-24: use run-bound headers; retain as-run exclusion policy

Decision: use the three verified permitted header/sidecar bindings from [audit017](reading/017-run-metadata-lineage.md), exclude the old pieman sub-001 preview from native-run evidence, and keep temporal origin certification partial until actual raw-to-surface mapping is supplied. Verified counts297/309/370 replace file-size proxies; rawTR1.5s/origin0 do not prove a derivative's complete temporal history. Owner: research agent.

The captured short guard rejects a309-frame shapessocial case for which the unchanged declared-grid resampler returns408finite synthetic-index outputs. Source and two logs establish15 aggregate short-rejection entries, not15 independently validated unnecessary unique-run exclusions. The primary session reports retaining as-run code/results and documenting its unintended stricter guard; no silent correction or rerun is requested. This is a natural source-consistency incident discovered after outcome, not another prospective success or a causal token-saving result. Next artifact: run-level temporal mapping and a visible deviation record under the primary workflow. Kill condition: no actual-crop, all-exclusions-invalid or prevention claim from partial lineage. Preserve all original results and the year-long research mission.


## 2026-10-25: record the producer timing limitation and stop metadata expansion

Decision: preserve the as-run analysis and disclose the uncertified event-to-surface clock; stop searching metadata as the default next task. [Audit018](reading/018-processing-report-timing.md) obtains ETag/size-bound producer reports for the same three permitted runs. All report STC applied; exact-version fMRIPrep20.0.5 and Nipype1.4.2 source do not explicitly set tzero. Modern AFNI help plus raw sidecar times suggest conditional reference shifts near0.69–0.72s, not certified historical commands or observed misalignment. Sidecars lack StartTime;0 actual crops certified. The prior guard deviation and all original outcomes remain preserved. Owner: research agent.

Next artifact: a separately registered ordinary check at a genuinely new normal-work boundary, with independent expected behavior, declared treatment of unknown metadata and fixed cost recorded before execution. No extra domain/model work to create an eligible case. Existing exact processing provenance may resolve the old timing limitation, but that historical audit does not need to block unrelated fresh boundaries. Kill condition: no retrospective013 success, automatic-test-selection claim, timing correction or prevention/token-savings claim from exposed metadata. C4 UNKNOWN.


## 2026-10-25: stop unenrolled workflow registration; avoid dependent coaching loops

Decision: stop registration015 before enrollment after the resumed StillHere session declines cross-project participation and reports the protocol unread. Status: protocol artifact VERIFIED; workflow evaluation NOT EXECUTED. [Results](../experiments/015-fresh-contract-registration/RESULTS.md) and the private stop record preserve the original72-hour deadline, pre-dispatch hashes, independent delivery and selected refusal.0cases executed/scored, no four-gate pass/fail. The participant's account of current user scope is reported, not independently adjudicated; do not override it, ask again, substitute a case or present lack of enrollment as a failed check. Owner: research agent.

Next artifact: the already proposed researcher-controlled selection-conformance protocol on saved native memory traces, with independent protected descendants and structural closure baseline. Keep exposure and supplied-root restrictions explicit; no model/executor/provider job before a separate protocol/budget. This is a different research continuation, not a replacement015participant. Kill condition: stop cross-session enrollment/coaching expansion without independent task participation; no claim of prevented errors or saved tokens from request delivery. Preserve the year-long mission, original013failure and018timing uncertainty; C4 UNKNOWN.


## 2026-10-25: retain reachability for impact, reject content-selection sufficiency

Decision: PIVOT the content-selection contract after [conformance016](../experiments/016-selection-conformance/RESULTS.md); retain unchanged closure for provenance impact/candidate generation. Evidence: VERIFIED constructed development counterexamples, no native repair or population claim. The full2x2x2set freezes focal-write support and root-link completeness before execution. Required8/8exact sets,8/8targets and56/56protected; observed2/8,4/8,52/56. Independent source/variant audit, separate BFS and fresh-process replay agree;225prior hashes unchanged,93repository tests pass. Original011control remains passing; no retrospective relabeling or selector patch. Owner: research agent.

Next artifact: a common semantic support/selection contract using saved actor-visible history and a strong ordinary evidence-reconciliation reference before any new model/executor comparison. Stop additional variants of this trace; they cannot validate generality. Kill condition: no learned/graph advantage, autonomous repair, prevalence or token-saving claim from these constructed selection cells. The year-long mission remains fixed,015remains unenrolled/unscored and C4 UNKNOWN.


## 2026-10-25: define claim evidence checks before another selector

Decision: adopt [selection checksE1–E8](knowledge/selection-checks.md) as the PROPOSED shared content-review contract, extending the existing ordinary010authority rules and011citation-versus-truth boundary. Status: definition/source-linked illustration VERIFIED as artifacts; semantic automation and efficacy UNKNOWN. Require scoped/versioned candidates, faithful claim coverage, field authority, independence/freshness, exact proposition comparison, protected facts, distinct provenance/goal status and mutation preconditions. SUPPORTED/CONTRADICTED/CONFLICTED/UNKNOWN lead to retain-content/repair-candidate/defer; contradiction never authorizes losing correct fields. Owner: research agent.

A post-hoc unscored walkthrough accounts for64candidate records across the8existing016controls and agrees with their exposed content partitions; it is not8/8new selector success or independent human adjudication. Original225prior hashes and016frozen/results evidence stay unchanged;93repository tests pass. Next artifact: freeze the source-derived extraction/authority/uncertainty verification rubric with ordinary historical-evidence reconciliation, matched rights and separate evaluator truth before any new policy/model/executor run. Kill condition: no automated selection/recovery claim from citation matching, typed annotations, a weakened summary, absent lineage or this walkthrough. Stop more016variants; preserve the mission and failed gate. C4 UNKNOWN.


## 2026-10-25: freeze the ordinary native-review workload before a policy trial

Decision: adopt corrected freeze002of [rubric017](../experiments/017-source-review-rubric/RESULTS.md) for a limited, exposed, read-only diagnostic. Evidence: PARTIALLY VERIFIED workload/source linkage; semantic automation/efficacy UNKNOWN. Reject freeze001before execution for a user/tool authority-role annotation error; preserve all25bound files and append rejection. V2supports the user's declared product label only, not independent catalog identity. No prior scores are edited. Owner: research agent.

Acceptance gates: exact12actor histories/13focals/56content/6goals, field-authority/source/version linkage,288prior hashes unchanged, repository check passes. Observed: all mechanical gates pass;93unit tests plus lint/format/smoke pass. Expectations40supported/8contradicted/8unknown are not policy outputs.0policy calls; runtime/model/tokenizer/context/budget registration is missing. Next artifact: read-only response validator and exact complete-packet runtime preflight.

Kill condition: no execution without separate runtime registration, no hidden-truth edits, no passing semantic/recovery/benefit claim from schema/hash checks. Admissible conflict/version-collision probes, full precision and independent semantic adjudication remain gaps. Preserve016's2/8gate and015'sunenrolled/unscored stop; C4 and token savings UNKNOWN.


## 2026-10-25: accept validator infrastructure, refuse insufficient runtime context

Decision: use [review_contract.py and actual saved-input checks](../experiments/017-source-review-rubric/NEXT_VALIDATOR_RESULTS.md) as mechanical admission only. VERIFIED implementation on Arch:15new adversarial tests/108total, CLI boundary acceptance/refusal, complete12request equality/token hashes,322prior files unchanged. Source-class/quote/version checks never certify semantic authority, entailment, complete extraction or objectives. Owner: research agent.

Acceptance gates: reject stale/hidden/mutation-invalid responses and duplicate JSON; preserve supported/unresolved index partitions; tokenize complete native context without truncation; fail budget excess; repository check passes. Observed: infrastructure gates pass. Specific frozen49152context capacity gate FAILS for case00252158tokens andcase00553379tokens with8192output each; retain original registration and all raw failures. No automatic cap change, dropped cases or model dispatch.0generation, semantic scoresnull.

Next artifact: actual runtime capacity/context-shift proof and separately pinned sufficient-context configuration, then bounded raw-token executor and independent semantic adjudication. Kill condition: no new policy call before runtime admission, no semantic/efficacy claim from schema checks, no silent budget change or loss of historical evidence. Original017freezes,016failed gate and015unenrolled/unscored stop remain intact; C4/recovery/prevention/savings UNKNOWN.


## 2026-10-25: reject two CPU resource configurations; continue with placement feasibility

Decision: keep the mechanical validator, preserve the49152context refusal, and reject both separately registered65536CPU cache configurations under their unchanged5GiBRSS ceiling. [Evidence](../experiments/017-source-review-rubric/NEXT_RUNTIME_RESULTS.md): VERIFIED observed startup threshold crossings5539762176bytes/q8and5553156096bytes/q4; owned processes stopped, no synthetic controls/policy calls/tokens generated. Transient bind refusal before second startup is separately retained, not a model retry. Owner: research agent.

Acceptance: prior immutable hashes408match,108tests pass, all12complete token-ID lists reproduce, new65536arithmetic fits. Actual allocated context/no-shift/raw-token/overflow gates remain UNSCORED because both startups stop for RSS. Do not admit an executor, silently raise memory/output/context caps, drop cases or truncate. No further live capacity attempt this session. These configuration failures do not refute machine feasibility or the research mission.

Next artifact: measured GPU/CPU placement and bounded batch/scratch registration using current RAM/VRAM. Static pinned-source/model metadata estimates support plausible resource pressure; they do not prove allocation cause or GPU capacity. Read-only Vulkan0inspection shows RTX4050withabout5800MiBfree. Kill blind launch retries and infrastructure-derived semantic/efficacy claims; preserve all earlier negative/stopped outcomes. Scientific/full semantic/native recovery and C4/savings UNKNOWN.


## 2026-10-25: accept limited positive-cap GPU admission; reject native zero-budget guarantee

Decision: [GPU allocation and positive-cap synthetic controls](../experiments/017-source-review-rubric/NEXT_GPU_RESULTS.md) VERIFIED in limited scope; full executor/policy/semantic admission pending.500prior immutable files and12complete request-ID lists unchanged;108tests pass. GPU/q4KV/batches64/32allocates65536/one slot/37offloadedlayers; sampledRSS~2.52GiB/freeVRAM>=798MiB.

Retain probe001empty earlyargv FAIL and probe002native n_predict0→1generated-token FAIL. Separately frozen probe003reserves1token: input1/output1/nontruncated PASS and65537-token explicit HTTP400context rejection PASS.3GPUmodel loads/3synthetic requests/2generated tokens total,0native policy calls; allserversstopped. No changed scientific gate, hidden retry or retrospective failure replacement. Owner: researchagent.

Require positive output reservations: existing017client refuses0before dispatch; source/observed zero-floor means native n_predict0is not a no-generation mode here. Next artifact bounded raw-token executor, explicit globalpromptcache policy, pre-dispatch input/output/call reservations, time enforcement, usage validation, preserved raw failures/no retry. Independent semantic adjudication and separately frozen trial still required. Kill full-capacity/quality/semantic/recovery claims from allocation/one-token controls. Preserve oldCPU/49152failures,0162/8and015unenrolledstop; C4/savingsUNKNOWN.


## 2026-10-25: adopt bounded executor infrastructure; require real model diagnostic next

Decision: accept [executor conformance](../experiments/017-source-review-rubric/NEXT_EXECUTOR_RESULTS.md) as VERIFIED infrastructure only. Gates: durable ID claim/no rerun or copied-plan bypass; positive pre-dispatch source/asset/token/context/call reservations; exact live metadata/globalcache0; total/per-call clock and failure cancellation; raw bytes retained, no retry; repository check. Evidence:15new/123total tests pass;559prior hashes unchanged; saved-input12positive/1negative constructed HTTP operations and duplicate refusal; real owned-cache0allocation/attestation passes without completions. Owner: research agent.

Do not count fixture UNKNOWN/defer reviews, artificial usage/EOS or injected attestation as native policy/semantic success. Current continuation1GPUload/0generated tokens. Positive fixture53.612s active includes verification overhead, not model performance. Actual source histories and oldzero-budget/CPU/GPU failures unchanged.

Next artifact: independently adjudicated scoped reference and separately frozen bounded model integration diagnostic, using the actual executor with complete input/positive output/cache/time budget. No broad framework/polish or infrastructure expansion until a specific observed defect requires it. Kill semantic/efficacy claims inferred from schema/fixture/allocation checks; retain every timeout/invalid response and all unexecuted cells. Full native prefill/8192adequacy/deadline behavior/semantics and C4/recovery/savings UNKNOWN.


## 2026-10-25: supersede executor001admission after a reproduced late-abort defect

Decision: reject001implementation admission and adopt the [narrow002correction](../experiments/017-source-review-rubric/NEXT_EXECUTOR_FIX_RESULTS.md) as VERIFIED for tested boundaries. A late owned-runtime reason could produce false COMPLETE; no model or scientific failure is inferred. Before editing, archive original five frozen bindings and save the correction protocol. Both new regressions fail on001; four added production lines propagate aborts at remaining-time and post-stop boundaries.125tests/lint/format/smoke pass;559prior immutable files and archived original hashes unchanged. Owner: research agent.

Acceptance: abort after last response and first visible during cleanup both force FAILED while preserving consumed reservations/evidence, existing successful paths pass. Kill any native-policy admission if either false COMPLETE recurs. No raw source/validator/budget changes, repair or retry. Original123tests, saved-input12positive/1negative HTTP fixtures and cache0allocation pass remain historical001evidence, not rerun on002. Correction0native loads/0native completions; full semantics remainnull.

Next artifact unchanged: separately freeze a bounded actual-model integration diagnostic and scoped independent semantic reference. This fix addresses an observed defect; further infrastructure expansion needs another concrete defect. Full native prefill/8192output/deadline/usage, C4/recovery/prevention/savings UNKNOWN.


## 2026-10-25: reject the60second native review configuration; preserve actual timeout

Decision: the [precommitted one-case native diagnostic](../experiments/017-source-review-rubric/NEXT_MODEL_DIAGNOSTIC_RESULTS.md) FAILS its primary completion gate. VERIFIED one load/one attempt with full8269input/8192reserved output, unchanged60second call ceiling. Generation begins but HTTP returns no body before timeout; no schema or semantic acceptance.803immutable files/42assets unchanged, owned server stopped, claim/reservation consumed, remaining11workload cases unexecuted.125tests remain historical; no code change. Owner: research agent.

Acceptance required EOS/strict usage/JSON/mechanical validation within the fixed limit, preserved evidence and stopped runtime. Do not move the failed gate, silently retry, substitute a case or call cancellation success a completed review.1903decode-log entries and periodic n_gen1855 are not final token usage. Resource samples stay within guards; runtime reason is request deadline exceeded. Paid$0, nonzero generation; final usage/semantic/C4/recovery/savings UNKNOWN.

Next artifact: separately declared changed-budget diagnostic design informed by measured launch-to-decode~16.732s and~43.97decode-event intervals/sec.203s for all8192tokens is only a one-run projection; actual required response size/quality remains unknown. Any future same-case follow-up must be disclosed as exposed/changed-budget and cannot erase this failure or support an unequal-budget method advantage. No more live attempts this session, no new framework absent a concrete defect.


## 2026-10-25: adopt300second completion design and explicit3600second parent backstop

Decision: freeze [changed-budget design](../experiments/017-source-review-rubric/NEXT_TIME_BUDGET.md), VERIFIED offline/planned native execution. Compute30+8192/32=286seconds and round to300. Prefill30seconds/decode32tokens-per-second are conservative chosen allowances from one incomplete run, not confidence bounds or guarantees. The unchanged preflight reserves time for all12actors, requiring total3600instead of720; disclose both time-field changes. Keep the actual plan tocase-001/one attempt, full8269input/8192output, all model/source/context/sampling/rights unchanged. Owner: research agent.

Gates: reproducible arithmetic; only two declared INPUT time changes; all12complete request/token files byte-identical under fresh offline preflight;888prior hashes preserved; new immutable plan identity unclaimed/no native dispatch. All pass. Preparation12CPUtokenizer processes/0GPUloads/0completions;125tests historical, no code patch. Preserve the60second FAIL, expose the new same-case/time-tuned design, and claim no matched-budget method advantage or semantic result.

Next command is recorded in the protocol for one native attempt. No further design approval required. Stop on any failure with raw evidence/consumed reservation and no repair/retry/escalation. A300second timeout or invalid/incomplete review shelves this model/format for batch execution until new evidence explains a change; a mechanical pass requires independent scoped semantic adjudication before opening other cases. Full quality/usage/native recovery/C4/savingsUNKNOWN.


## 2026-10-25: classify resource failure; fix abort escalation and redesign source ownership

Decision: [registered300-second attempt](../experiments/017-source-review-rubric/NEXT_TIME_BUDGET_RESULTS.md) FAILS GPU resource gate, review quality UNSCORED.1load/1case001request,183MiBfree<512guard, no completed HTTP body, deadline not reached. Preserve RemoteDisconnected and latched GPU headroom reason separately. Own server's graceful cleanup stalls; verified owned-only manual SIGKILL after160.255s. No other process attribution or intervention. Owner: research agent.

Adopt003owned-abort correction after archiving original source/test. Two-second grace then owned Popen kill, first reason preserved, escalation cancelled/joined during stop. Acceptance: SIGTERM-resistant child terminates while unrelated child lives; resource abort releases blocked HTTP;127tests/lint/format/smoke pass. Both regressions expose old behavior.1005files unchanged plus2original source snapshots verified.0additional model calls; actual Vulkan post-fix behavior untested.

Do not increase300seconds or infer a semantic/model-quality failure from resource preemption. Separately verified contract defect:52source hashes absent from actor request but exact hashes required with no computation tool. Host hash-only witness proves mechanical sensitivity, not an observed model hash error. Chosen v2boundary has model source IDs and harness-owned frozen request/version envelope, unchanged raw policy response, no semantic repair/gold leakage. V2DESIGN ONLY; current native batch not admitted pending adversarial binding conformance/resource availability. Next implement that narrow boundary with fresh frozen representation and independent scoped semantic adjudication before expansion. Kill stale/wrong-case binding acceptance and any automatic cap escalation. C4/recovery/savings UNKNOWN; mission unchanged.


## 2026-10-26: adopt source-binding v2locally; keep native dispatch separate

Decision: [new prepared source-binding boundary](../experiments/017-source-review-rubric/NEXT_SOURCE_BINDING_RESULTS.md) VERIFIED for local integrity/conformance. One exact request/ID/case/source/code context, pin frozen before response, unchanged raw model bytes, separate deterministic version envelope. Reuse unchanged v1mechanical validator; forbid model hash/unknown fields rather than stripping them. No evaluator hints, semantic repair, provider framework or new scorer. Owner: research agent.

Gates pass:14adversarial tests/141repository checks;1113old files unchanged; all12actor packets preserved; actual pinned CPU tokenization and13focal/12goal constructed bindings; CLI invalid raw preserved/exclusive output refusal. New input210760/case0018266; no claim of semantic coverage, model-quality or savings. A well-cited wrong value remains an explicit unscored witness.0GPUloads/0nativepolicycalls.

DDIA: shippable for tested single-trusted-writer local binding; native pipeline incomplete. Binding hash is not authentication or proof of tokenizer/provider origin. Native-v2adapter NOT IMPLEMENTED; old executor must continue refusing new bytes. Next explicitly version adapter/request/profile/binding/code/plan and verify no-model dispatch/consumption conformance before one bounded native run; keep300second/8192output/512MiBguard. Kill any accepted stale/swapped binding or semantic edit. No batch expansion until independent scoped semantic adjudication; VRAM pressure cause/native post-fix shutdown remain unknown. C4/recovery/savings UNKNOWN.


## 2026-10-26: admit explicit v2composition; retain native observation gate

Decision: [versioned executor integration](../experiments/017-source-review-rubric/NEXT_EXECUTOR_V2_RESULTS.md) VERIFIED for controlled composition. Keep process/budget/runtime ownership in unchanged003runtime; add explicit schema2profile pinned to adapter/binding code and preflight, with all12case bindings checked before startup. Capture exact case binding before dispatch, preserve decoded content/raw HTTP separately, reuse unchanged mechanical validator. Schema1must refuse v2admission. Archive old executor source; never replay old source-pinned plans against changed code. Owner: research agent.

Acceptance passed:16new/157total tests, fresh12CPUtokenizations with byte-identical v2requests/IDs,12v2positive/1v2negative/1v1positive local HTTP checks, consumed-copy refusal,1377prior paths unchanged plus archived original source. Native GPU/model calls0; fixture usage/attestation synthetic. Kill stale/swapped identity acceptance, silent repair/downgrade, false COMPLETE after abort or retries. Local integration is not semantic validation.

Next artifact: distinct exposed format-changed case001native diagnostic using new prepared/unclaimed schema2plan,8266input/8192output/300seconds/512MiBguard unchanged. Current VRAM/post-fix Vulkan/full response usage require observation; historical capacity controls alone do not certify them. No automatic cap increase or batch expansion; independent scoped semantic adjudication follows a mechanical success. C4/recovery/savings UNKNOWN; mission unchanged.


## 2026-10-26: SHELVE raw-JSON native format; require offline chat-boundary proof

Decision: [native v2diagnostic](../experiments/017-source-review-rubric/NEXT_V2_NATIVE_RESULTS.md) FAILS precommitted EOS/completion gate: exact8266input/8192output, stop_type=limit. Resource guards pass, shutdown graceful/no force-kill;0accepted reviews,1consumed claim,other11cases unexecuted. Keep raw failure/1621prior bindings, no repair/retry/cap escalation. Current model/raw-JSON configuration SHELVED for batch, not the year-long mission. Owner: research agent.

VERIFIED: native model exposes chat framing while actual request/tokens omit it; output repeats metadata12times and has0records arrays. ASSUMPTION: absent role framing contributes to continuation behavior; no controlled generation comparison yet. Offline3CPU-tokenizer witness proves literal markers with old no-parse-special flags do not become role controls; manual branch candidate8274tokens retains full payload but is not admitted/native-tested or independently renderer-validated.

Next artifact: separately versioned complete wire-framing design/admission proof, native template/renderer agreement, exact payload/actor preservation, controlled special IDs and literal delimiter collisions. Kill stale/swapped binding, unverified template substitution, data promoted to protocol tokens or hidden semantic/budget changes. No new native trial until those gates; no grammar/prompt/model/seed/budget confound.157historical checks/code unchanged; native abort-force path, semantic quality/C4/recovery/savings UNKNOWN.


## 2026-10-26: verify chat boundary; SHELVE local reviewer batch after cross-format source failures

Decision: [correct framing](../experiments/017-source-review-rubric/NEXT_CHAT_FRAMING_RESULTS.md) VERIFIED in12independentCPU/renderings and actualnative template/wire/literal controls.173checks pass. Explicit profile/wire binding preserves originalactor/payload,rawpolicy and onlyharness-owned controlIDs; old sources archived. Native EOSJSON review still fails mechanicalfields/spans/types/classes and source-role hostaudit. Do not repair it into a passing run. Owner: research agent.

Proceed with a separately designed [ordinary-language control](../experiments/017-source-review-rubric/NEXT_ORDINARY_TEXT_RESULTS.md), not a retry ofmachineformat. Sameactor/model/framing/seed/time/output/resourceceilings; actualinput differs afterremoving machineformat demands. Its EOStext reflects2narrowintent predicates but maintains unsupportedexternalstatus/eligibility certainty. VERIFIED5citedhistoricalsteps directlyshare1generatedroot; consistencyisnotindependentcorroboration. Hostsemanticassessmentnotindependenthuman/fullprecision; no methodadvantage or token-savings claim.

Enforce SHELVE ontestedlocalreviewerconfigurations forbatch, stableyearmission. Native2separatelyfrozen attempts/resources/cleanupsobserved,0acceptedmachinereviews,paid$0. Furtherformatpolishwouldimproveartifactwithoutreducingprimarysource-authorityuncertainty. Nextsource-root/field-authorityrefutationreference with source-onlywitnesses andscopedadjudication beforeanynewmethodcomparison orlargernativebatch. Killcountingderivedcopiesasindependentsupport; nofurthernativecalls tochasepass. C4/recovery/prevention/savings/novelty UNKNOWN.
