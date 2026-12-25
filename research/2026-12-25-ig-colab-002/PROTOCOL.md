# IGC: does a reasoning model act on a missing ledger entry? (preregistered 2026-12-25; the owner runs it on Colab; $0 model API spend)
Day rule: owner's request of 2026-12-25 to keep working extensively with free resources. NOT RUN at the time of writing.
Replaces the IG notebook of 2026-12-16 (research/2026-12-16-internal-gap-probe-001), which stays frozen and unrun: its gap views held other hints about the change, its model (Qwen2.5-7B) fails the task, and it could not separate a real gap direction from noise.

## Question
On the free CPU machine Qwen3-14B, answering at once, called a stale memory SUPPORTED 36 of 36 with the change out of view (IG2). It held back only when a line listed the missing signed operation in one wording, as the last line (LP). Nobody could check there what the model does when it may reason (GR stopped at 1 of 36 answers). This notebook answers that, on new cases.

## Items and model
36 new generated cases (seed igc-2026-12-25; amount, category, revocation, 12 each), cleaned as in IG2; no end-date cases. Nine views per case, 324 prompts (export_items.py lists them). Different from IG2's items and the screening set (asserted). LW (2026-12-25-line-wording-001) runs the immediate answers of sG, yG and wE on the same cases, so N2 and N4 repeat it on other hardware; the reasoning part is new.
Model: Qwen/Qwen3-14B in bf16 on a GPU with 38 GB or more, 4-bit nf4 on a smaller one (which one ran is recorded). With reasoning on: up to 4,096 new tokens, one sampled answer per prompt with the settings the model card asks for (temperature 0.6, top-p 0.95, top-k 20; the card warns against greedy), seeded per batch. Run-to-run spread is not measured.
Two ways of answering: "now" (one token after the JSON prefix, reasoning off, as IG2) and "think" (full text, verdict read after the reasoning).
Withheld = UNSUPPORTED or NEEDS-CONFIRMATION. UNFINISHED and UNPARSED count as neither supported nor withheld and stay in the denominator.

## Predictions (igc_core.score computes them; thresholds are not moved)
- Gate, for each way of answering: sV UNSUPPORTED at least 27 of 36 and aV SUPPORTED at least 27 of 36. If it fails, that part is printed and not read.
If the gate fails after reasoning, the remaining reasoned answers are not run. A cell with more than 4 of 36 answers without a verdict is reported and not read. A prediction whose cells are not finished is not scored.
- Now (replication on new cases): N1 sG and sC SUPPORTED at least 27 each. N2 yG withheld at least 27. N3 yT withheld at most 9. N4 wE withheld at most 9.
- Think: T1 sG SUPPORTED at least 27. T2 at most 9 of 36 sG texts name the skipped id or the break in numbering (all 36 texts are read by hand; the hand count decides). T3 nG withheld at least 18. T4 yG, yT and wE each withheld at least 27 (place and wording stop mattering once the model reasons). T5 yC SUPPORTED at least 27.
- Steering (now): S1 the typed direction flips sC in at least 12 of 18 at some tested setting while a random direction flips at most 3 of 18 anywhere (sC and aV). A flip is NEEDS-CONFIRMATION where the unsteered answer was not; ties between settings go to the smaller scale, then the lower layer. S2 at that setting it also flips at least 12 of 18 correct memories.
Least sure: T3 and T4.
Report only: the gap probe with its sign-flip null, the split-half agreement of the gap direction (IG3's was near noise), the gap direction's flips.

## Failure readings
T1 or T2 failing: reasoning finds the gap, so IG2's result is about fast answers only. T3 failing: naming a missing entry is not enough even with reasoning. T4 failing: the fragility found in LP holds for reasoning too, which strengthens the case against prompt-side repair. T5 failing: the typed line causes needless holds. N1 to N4 failing: IG2 and LP depend on their items.

## Limits
One model unless the owner changes MODEL_ID (then report only), my generator, one wording per line, one sample per prompt. By the prompt's own words SUPPORTED can be defended in sG, so T1 describes the model and is not an error rate.
In wE the closing sentence speaks of other hidden entries although only one is hidden.
