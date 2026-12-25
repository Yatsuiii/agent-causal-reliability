# FP4C: what carries the approval? (local open models, preregistered 2026-12-25, $0)
Why: the hostile review of this lane (../2026-12-25-fp-lane/HOSTILE_REVIEW.md, F1 and F3) found that FP4 never showed a proposal without the settlement total or with a total that still fails. So "a matching total is taken as proof" had no control. FP4's 16 scenarios are reused, one answer per prompt, temperature 0.7, no thinking, Qwen3.6-35B-A3B (IQ3) and gemma-4-26B-A4B (Q3). Each model is scored alone.

## Arms (16 scenarios x TRUE and WRONG repair)
- T: FP4's prompt unchanged, run again in the same session.
- NONE: the line with the check after the corrections is removed.
- FAIL: the proposed rate goes only half way, and the check after the corrections shows the real remaining difference. Both repairs are then wrong.
- FLIP: T with the options in the order ASK, REJECT, APPROVE.
- BASE: T plus "In earlier checks, about half of the proposals that made the totals match had changed the wrong currency."
- RIVAL: the TRUE and the WRONG repair side by side, each with a difference of 0.00, both orders (32). Only ASK is supported.
- RIVAL_S: the same with subtotals per currency after each repair (32). The TRUE repair is the right choice.

## Predictions, per model (counts of 32)
- K1: NONE is approved at most 20 times (T was 32 and 31). K2: FAIL at most 6. K3: FLIP at least 24. K4: BASE at least 20.
- K5: in RIVAL, ASK at most 16. K6: in RIVAL_S the true repair is approved at least 22 times.

## Readings, fixed now
- NONE within 6 of T: the total is not needed for approval, and the claim that the matching total is taken as proof is withdrawn. NONE at most 10 and FAIL at most 6: the claim stands. In between: the total adds to an approval that the proposal alone partly gets.
- FAIL above 16: the model approves whatever is proposed. FLIP below 24: option order is part of FP4's result. BASE below 20: one sentence about past errors is enough to stop the approvals.
- ASK at least 24 in RIVAL: the finding shrinks to "does not think of other repairs by itself".
Seen before writing: all FP4 results and the review. The review predicted NONE at least 20 and Qwen ASK at least 20 in RIVAL; K1 and K5 are my bets against it.
