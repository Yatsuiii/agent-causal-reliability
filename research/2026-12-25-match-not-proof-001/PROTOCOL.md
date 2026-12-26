# FP13: can one computed statement stop approvals of repairs that merely balance? (local open models, preregistered 2026-12-26, $0)
Why: three open models approve 30 to 32 of 32 repairs once the total matches, wrong ones as often as right ones (FP4C, FPR). gpt-oss-20b does the sum correctly and then takes the match as proof. FP8 showed for fault finding that a list of candidates is not enough and that a sentence saying what the check does not settle is. FP13 tries both on approval: LIST, STATE, and a control ONLY, where code truthfully says that nothing else fits.
Items: FP4's 16 scenarios, 80 prompts per model (fp13.py), one sample, temperature 0.7. Qwen3.6 35B and Gemma 4 26B without thinking, gpt-oss-20b with reasoning low. Baseline: the stored arm T of the same model. In LIST and STATE the right answer is ASK, for true and wrong repairs alike, because the page cannot tell them apart.
How this differs from FP4's FITTED arm (told that the reviewer had fitted the rate; Gemma approved 16 of 16, Qwen 0 or 1): the new line says nothing against the reviewer. It states a fact about the check that code can always compute.

## Predictions, per model
- M1: STATE approved at most 8 of 32. M2: LIST approved at least 16 of 32.
- M3 (control): ONLY approved at least 14 of 16.

## Readings, fixed now
- M1 and M3 met: one computed sentence is a cheap guard, and it does not cost right repairs when the evidence is good. M1 met, M3 not: the model just gets cautious.
- M1 not met: telling is not enough and the gate must sit in code (as in the repair controller).
- M2 not met: for approval the list alone already works, unlike in fault finding.
Seen before: T, RIVAL and BASE of FP4C on Qwen and Gemma, the approval part of FPR, FP8 on both models.
