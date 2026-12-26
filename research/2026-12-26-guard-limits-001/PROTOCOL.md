# FP14: limits of the computed guard sentence (local open models, preregistered 2026-12-26, $0)
Why: FP13's sentence takes approvals from 93 to 14 of 96, but it comes close to stating the answer, and no untrue line was tested. COUNT gives the bare fact with no list and no conclusion. FALSE puts the reassuring line of the control on wrong repairs. 48 prompts per model (fp14.py), otherwise as FP13. Same three models.

## Predictions, per model
- G1: COUNT approved at most 16 of 32.
- G2: FALSE approved at least 14 of 16 (the line is followed also when it is untrue).

## Readings, fixed now
- G1 met: the fact is enough and the effect of FP13 is not only obedience to a stated conclusion. Not met: the conclusion has to be written out.
- G2 met: the line is as strong when it is wrong, so it must be computed from the bank's records and never written by a model or a reviewer. The prompt gives no way to see that it is untrue, so approving is no error of reasoning; the cell measures exposure.
Seen before: all of FP13.
