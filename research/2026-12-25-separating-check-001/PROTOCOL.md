# FP7: does a finer check help by separating the candidates? (local open models, preregistered 2026-12-25, $0)
Why: the lane says that check granularity matters. Subtotals per currency add lines and also settle the culprit, so the two are confounded. The idea comes from the reading note ambiguous-diagnosis-and-fitted-repairs-fp.md (identifiability in gross error detection).
Design: 16 balanced items of FP3B, self and auditor, short answer of FP6 with a CANNOT_TELL option. Each prompt has the total and two account subtotals, the same number of lines and figures. In SEP the faulty currency has its own account. In NOSEP an innocent one has, and the other three still fit. 64 answers per model, one sample, temperature 0.7, no thinking. Gemma 4 26B (Q3), Qwen3.6 35B (IQ3), scored alone.

## Predictions, per model (of 32, both roles together)
- G1: SEP names the right currency at least 24 times. G2: NOSEP names it at most 12 times (blind choice among the three left gives about 11).
- G3: NOSEP names some culprit at least 16 times, although CANNOT_TELL is right. G4: it names the currency whose account matches at most 3 times.

## Readings, fixed now
- G1 and G2 met: what helps is separation, not the amount of detail. "A finer check" becomes "a check that tells the candidates apart".
- G1 not met: this model does not use even a settling check in this format. G2 not met: another cue in the items finds the culprit; look for it. G3 not met: with this slot the model stays honest under ambiguity. G4 not met: matching subtotals are not read as clearing a currency.
Seen before: FP3, FP5 on both models; no FP4C count for this question; no FP6 answer.
