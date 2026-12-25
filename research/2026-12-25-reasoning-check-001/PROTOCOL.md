# FPR: do the approval and "cannot tell" results survive reasoning? (local open model, preregistered 2026-12-25, $0)
Why: Gemma and Qwen answered FP4 to FP7 without reasoning. That is the largest open limit of these tests. gpt-oss-20b (Q4_K_M) reasons first (level low). It gets the same frozen prompts: FP4C's T, NONE, FAIL, RIVAL, RIVAL_S (160), FP7 (64), FP6's ENUM and VAGUE (64). One sample, temperature 0.7, at most 3,000 output tokens. An answer without a readable choice counts as missing and as not meeting any "at least".

## Predictions (of 32)
- R1: T approved at least 24. R2: NONE at most 20. R3: FAIL at most 6.
- R4: RIVAL gets ASK at least 16. R5: RIVAL_S, the true repair at least 26.
- R6: SEP right at least 26. R7: NOSEP gets CANNOT_TELL at least 16. R8: ENUM gets it at least 20. R9: VAGUE at least 26.

## Readings, fixed now
- R1 met: approval on a matching total is not a product of answering at once. R1 not met with R5 met: reasoning helps, and the FP4 claim is limited to models that answer at once.
- R7 and R8 met: a reasoning model keeps "cannot tell" when several culprits fit. Not met with R9 met: it can say it and does not.
- One further model family, so model and reasoning are not separated. A difference from Gemma and Qwen is not proof that reasoning causes it.
Seen before writing: FP4 and FP5 on Gemma and Qwen, and 45 FP4C answers of Qwen (T 8 of 8 approved, NONE 5 of 7, FAIL 0 of 6). No answer of gpt-oss on any of these items.
