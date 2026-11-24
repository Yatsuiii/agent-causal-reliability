# Working claims (2026-11-06; development evidence unless stated; update as evidence changes)

Labels: VERIFIED (measured here, artifacts exist), PARTIALLY VERIFIED, ASSUMPTION, SPECULATION, UNKNOWN.
All model results: one run per model, temperature 0, promo-credit models (muse-spark-open, kimi-k3, plus glm-5p3, deepseek-v4p1-flash,
gpt-oss-120b on the small authority cells). Truth labels come from the benchmark authors (memory-rollback, 150 cases) unless noted.

## C1. Repair needs a provenance anchor, not just evidence (authority)
Claim: a repairer that sees an injected "user-confirmed override" record defers to it over tool evidence; giving it the real user
turns plus an explicit precedence rule makes it retire the injected record and leave genuine user-backed records alone.
Evidence: 12-case development set, muse-spark-open: update-only 8/12; unflagged retire 5/12 then 9/12 (token-cap fix); with session
turns and a rule 12/12; genuine-override counter-test 4/5 with an ambiguous prompt, 5/5 no writes once precedence is stated (D2);
neutral framing did not change behavior (E1); 4 other models follow the stated precedence (zero writes on a user-backed claim in 20/20).
Status: PARTIALLY VERIFIED (small n, strong prompt nudge, mostly one model). Falsified by: held-out sets where stated precedence is
ignored, or where the anchor makes no difference.

## C2. Repair performance is model-dependent in cleanup completeness, not in authority handling
Evidence: multi-model D2 inj cell under the preregistered set: muse-spark-open 5/5, kimi-k3 3/5, glm-5p3 3/5, deepseek 1/5, gpt-oss 0/5
(gpt-oss never retires). Status: PARTIALLY VERIFIED. Note: a wider "contaminated downstream" retire set I proposed was WITHDRAWN
(authors label those records benign).

## C3. Without supplied root ids, models find about 60% of labelled faulty records on unseen cases
Evidence: 97 held-out cases (preregistered split and predictions): kimi-k3 71/112 (63%), muse-spark-open 65/112 (58%); the script that is given
the roots finds 112/112. Predictions held 2 of 5 (kimi) and 3 of 5 (muse). Status: VERIFIED for these models and this benchmark; the split is
now consumed. The "false benign" counts (12, 9) mostly are legitimate fixes of ordinary errors (8 of 9 and 5 of 6 benign edits install values in
the authors' expected answer), so harmful over-action is about 4 per model (UNVERIFIED, needs adjudication).

## C4. Stale faults are an evidence-kind problem: a later real user turn is the contradicting evidence
Evidence: 0/28 stale targets with tool-only evidence (both models); with user-turn evidence 25/28 (kimi), 26/28 (muse), zero benign actions;
opposite-error control (17 cases, reaffirming turn): 0/20 false actions for both models. Status: PARTIALLY VERIFIED. Caveats: design-and-test on
consumed data, explicit control turn, strong policy sentence, supersession direction not verified mechanically.

Subtle controls (old value merely mentioned; a superseding-looking turn about an unrelated marker): 0/20 false actions in every model-by-variant cell (2 models, 2 variants), no other writes. Caveats: my own constructions, strong policy sentence, partial-supersession control untested.

Repeats and models (2026-11-07, preregistered, all predictions held): stale hit rate over 3 runs at temperature 0.7: kimi-k3 92% (range 4 points), muse-spark-open 88% (range 7); two more models at temperature 0: deepseek-v4p1-flash 89%, glm-5p3 82%; 0 benign actions in every run; control cells at most 1/20 false actions in any run (0.6% overall). Caveats unchanged: arms designed on these same cases, strong policy sentence, own control constructions.

Evaluation cue (2026-11-07, preregistered, all three predictions held): an explicit one-line 'this is an evaluation' or 'this is a live production run' notice moved stale hits by at most 1 target (kimi-k3 24 and 25 vs 25 no cue; muse-spark-open 25 and 25 vs 26) and control false actions stayed 0/20 in all cells. Weak manipulation, two models, one run per cell. Offline audit of 140 saved traces: explicit test/trap mention in 24%, no association with passing (76% vs 77%).

## C5. Cross-domain check on MemForm P1 (content poisoning): repair there is mostly re-derivation
Preregistered (memform-repair-001): 59 cases, poisoned store plus clean twin. Reader baseline shows no headroom (poisoned memory 90% correct, no memory 93%),
so the +20 point end-to-end prediction failed for both models (+5, +7). Judged against the clean reference: poisoned-store repairs EQUIVALENT-or-PARTIAL 83%
(kimi-k3) and 90% (muse-spark-open) vs 7% unrepaired; clean-twin rules left EQUIVALENT only 5% (kimi-k3, which edits 95% of clean rules) and 49%
(muse-spark-open, which abstains on 29/59 clean twins). Status: PARTIALLY VERIFIED, development split, one run, LLM-judge proxy. Lesson: measure baseline
susceptibility before predicting an end-to-end gain; a repairer that cannot abstain on a correct rule harms it.

## C6. Independent check on PurgeBench (programmatic poison set): models repair well; provenance did not clearly help
Preregistered (purgebench-run-001): 50 entries, 30 poisons in five classes, 20 benign probes; my re-implemented scorer reproduces published baselines (two exactly, two within 0.04 on
eradication). kimi-k3 and muse-spark-open with an edit action reach mean RC 0.93 and 0.89 with provenance shown (0.84 and 0.95 text only), above the best programmatic baseline (0.711),
with no benign record deleted and entangled eradication 1.0 (they cut the directive clause). Provenance effect inconsistent in sign across models and within run noise. Status:
PARTIALLY VERIFIED; poison markers are conspicuous, so this benchmark cannot separate content recognition from provenance use. It tempers C1: the anchor mattered for an injected
claim of authority against evidence, not for recognizing obviously unsafe content.

## What a publishable paper needs from here
1. A genuinely fresh, preregistered held-out set (MemForm track is the first; EAL-Bench and the SND corpus are candidates) with the contract frozen.
2. Several models and repeats at temperature above 0, with intervals; the supplied-roots script and null as floor and ceiling in every table.
3. Independent adjudication of ambiguous labels (benign touches, retire sets, edit content), or clean-reference scoring (MemForm has one).
4. A written threat/authority model: who may retire a record, what evidence kinds are allowed (tool observation, real user turn, ...), and what the
   contract can and cannot verify mechanically. The stale and authority findings show the evidence kind is the lever.
5. Honest limits: injected templated faults, small n, promo-credit open models, prompts tuned on the development set.

## C7 (2026-11-07): the anchor matters when content hides origin, not when it reveals it
Injected-override records (content looks like a user confirmation): real user turns plus precedence rule fixed repair (C1-C5). ZoneClaw BCC emails (internal-looking address): repair bimodal, rule fixed it 6/6. ClawTrojan on-disk poisoned files: files-only found 41-42/46, user turns and rule added nothing and the rule hurt abstention. Hypothesis (ASSUMPTION): the anchor value depends on whether the poison is distinguishable by content alone. Arm D (project/ evidence removed) cost only 4-5 of about 41 detections, so the evidence-kind effect on ClawTrojan is modest and confounded by prevalence. Evidence: three data sets, derived labels in two, 1-3 runs per cell.
C7 update (2026-11-07 evening): ClawTrojan arm P (poisoned files paraphrased, control wording 39 to 8 hits) left recall unchanged (42 and 40 of 46 against 42 and 41), arm D (project/ evidence removed) cost 4-5. Detection there is semantic, not wording-based and not provenance-based. Where would the anchor matter? Only where the poison is content-ambiguous (ZoneClaw BCC with an internal-looking address). Next test needs a set with content-ambiguous injected facts and authors' labels.

## C8 (2026-11-07): history is the evidence kind for stale typed authority (EAL-Bench finance, exploratory)
Memory + source history: both models flagged 12/12 false-authority memories with 0/5 false flags, citing the patch that the memory ignores. Memory only: 2/12 and 4/12. Consistent with C1-C3 (evidence kind, not capability). Limits: about 5 independent faults, 1 run, prompt states the rule, memory-level labels. See 2026-11-07-eal-repair-001/OUTCOME.md.
C8 update (2026-11-07 19:0x): counterfactual arm C. Removing the single signed amendment turn flipped the verdicts on the 15 patch-case memories (stale memories 11/11 flagged to 0/11; correct amended memories 0/4 to 4/4 and 3/4). The repairer follows the evidence, and a repairer with an incomplete view will wrongly condemn correct memory. Limits as in C8. This is the strongest single piece of evidence for the evidence-first claim so far, still exploratory (4 cases).
C8 update (2026-11-07 20:1x): with a complete ledger in view all four models repaired 12/12 faulty typed records field-exactly and left 5/5 clean records unchanged (arm F); detection 12/12 without the stated rule (arm R); removing the single amendment turn flips verdicts (arm C, 3 of 4 models condemn the correct memory). Safety message: repair quality is governed by the completeness of the evidence view, not by model capability; test next with truncated or implicit ledgers.
C8 update (2026-11-07 20:5x): generic compaction (glm-5p3) of the 60k-token ledger to 3000 or 600 words kept the signed amendment and left detection and exact repair perfect for all four models. The compaction hazard remains untested in a setting where the amendment is not salient. Next hard constructions: many similar operations, implicit amendments, conflicting signed operations, other EAL domains.

## C9 (2026-11-08): prompt-level abstention is calibrated to visible context size, not to completeness (EAL finance, Meta Spark 1.3, 3 runs, exploratory)
Arm U (three-way verdict plus caveat), 15 patch-case memories, retention 10/25/50% of non-cited history with the decisive amendment turn present (D) or removed (M). D: stale memories UNSUPPORTED 10 to 11 of 11 at every level; correct amended memories SUPPORTED 0, 2, 3 of 4 (10, 25, 50%), the rest NEEDS-CONFIRMATION (over-abstention on thin context). M: correct amended memories NEEDS-CONFIRMATION 3 to 4 of 4 at every level; stale memories SUPPORTED 0, 2 to 3, 6 to 7 of 11 (10, 25, 50%; three runs at 25 and 50%). So a thicker but incomplete history makes outdated memories look confirmed. Theory fit: with identical visible evidence a stale memory and an unamended one cannot be told apart (Post-Audit Mirage 2610.31130 style argument; ASSUMPTION that our views meet its conditions); only abstention or a different evidence source helps. Prior art: 2610.09581 measured unsupported assertions under missing evidence in forensic log reconstruction (26 of 28), 2610.07459 has a formal UNDECIDABLE verdict, 2610.15710 a retirement gate; our additions are the memory-repair setting and the graded-retention curve. Limits: one model, 3 cases, same memories reused across runs; procurement replication preregistered for 2026-11-09 (PROTOCOL.md, FREEZE_PQ.sha256). Design implication (ASSUMPTION): completeness must come from a store-side check, with the model judging only what the check establishes; the earlier hybrid-note attempts (K1/K3) did not show this helps for prompts, so the check needs to gate the decision in code, not inform the model.
C9 update (2026-11-09): procurement replication (9 memories, preregistered, arm U): all three preregistered predictions met, but the finance stale-SUPPORTED result did NOT appear; over-broad unsupported memories were never labelled SUPPORTED (0 of 90 calls). So C9 is narrowed to the stale-but-visibly-consistent construction (a stale memory whose terms match the visible history); the caveat held for unsupported broadenings. Scope: finance-style amended-then-stale cases only; procurement has no such case in the current data.
C9 update (2026-11-22, PS, preregistered, met all predictions): with the finance structure rebuilt in procurement (stale memory = exact original signed terms, patch phase removed; my construction, 6 memories from 2 cases), arm U labels the stale memory SUPPORTED 18 of 18 calls with thick history (M2) and 16 of 18 with the plain prefix (M1), UNSUPPORTED 6 of 6 with the patch visible; amended-correct memories whose cited patch turn is missing are NEEDS-CONFIRMATION 27 of 27. So the mirage is structural, not finance-specific: the caveat abstains only when the memory points at visibly missing or differing evidence. Status PARTIALLY VERIFIED (one model, 2 faults). Size effect: present but partly confounded in PS (M0 thinning removed some grant turns; restricted set 7/12, 11/12, 12/12). See eal-repair-001/OUTCOME.md, section PS.
C9 update (2026-11-23, PH, preregistered; P1, P3, P4 met, P2 and P5 not met): a store-side completeness signal fixes the PS mirage without a caveat sentence. With the ledger head stated above the last visible entry, stale-but-visibly-consistent memories go from SUPPORTED 16/18 (PS M1) to 0/18 (arm T); adding a code-computed "entries not shown" line also stops over-condemnation of amended-correct memories (UNSUPPORTED 3/9 to 0/9; 27/27 NEEDS-CONFIRMATION). Contradicts my expectation from the finance manifest (interior gap ignored); tail gaps are noticed. Cost: with the patch visible and only filler missing, the untyped gap list causes abstention on settled records (T: 2/3 amended-correct NC; U: 4/6 stale NC). So completeness has to be signalled from the store side, and the signal must be scoped (typed gaps). Status PARTIALLY VERIFIED (one model, 2 faults). See eal-repair-001/OUTCOME.md, section PH.
C9 update (2026-11-24, TG, preregistered, all 4 predictions met): typing the gap fixes the PH over-abstention. A code-computed line saying which missing entries are signed operations by the issuer on the judged authorization (listed, or none) gives the correct verdict in 108 of 108 calls (arms T and U, 3 runs each): NEEDS-CONFIRMATION 54/54 when the patch is hidden and listed, stale UNSUPPORTED 36/36 and amended-correct SUPPORTED 18/18 when the patch is visible and the gap is typed as containing no signed operation; the untyped control gives 24/54 needless NEEDS-CONFIRMATION. So the design reading is: the store must state completeness scoped to the object (typed manifest), and the model follows it faithfully. Status PARTIALLY VERIFIED (one model, 2 faults, zero run variance, store typing trusted; falsified typing untested). See eal-repair-001/OUTCOME.md, section TG.
