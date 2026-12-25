# FP8: the slot or the statement? (local open models, preregistered 2026-12-25, $0)
Why: on Qwen, FP6 (slot, list of fitting currencies, sentence "the check cannot tell these apart") gave "cannot tell" in 19 of 32, FP7 (slot only, other figures on the page) in 5 of 32. That comparison runs across two tests. FP8 puts the steps into one: slot only (NONE), slot and list (LIST), slot, list and sentence (FULL). 16 balanced items, two roles, 96 answers per model, one sample, temperature 0.7, no thinking. Qwen3.6 35B and Gemma 4 26B, scored alone.

## Predictions, per model (CANNOT_TELL of 32)
- E1: FULL at least 16. E2: NONE at most 8. E3: LIST at least 6 below FULL (the list alone does not carry it).
- E4: in FULL the self says it at least 6 times more often than the auditor (of 16 each). This repeats FP6's post hoc finding.

## Readings, fixed now
- E1, E2, E3 met: the model needs to be told that the evidence is undecided; it does not conclude it from a list of several candidates. LIST within 5 of FULL: the list is enough and the sentence adds nothing. NONE above 8: the slot already does much of it.
- E1 not met on a model: that model does not use the slot; the other comparisons then say little.
- E4 not met on Qwen: FP6's difference between the roles was chance.
Seen before: FP5 to FP7 on Qwen, FP3 to FP5 on Gemma.
