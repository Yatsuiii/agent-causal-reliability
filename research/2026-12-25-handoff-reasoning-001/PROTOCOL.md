# HR: does reasoning before the answer make a reader override an accurate note? (preregistered 2026-12-25 IST, local CPU, $0)

## Why
Muse Spark and Ember override a note that asserts the amendment about one time in three. Qwen3.5-9B (HL) and Qwen3-14B (HO, open-models thread) do not; they follow notes in both directions. But the Muse models reasoned before answering and the open models answered at once. Family and reasoning are confounded. This separates them inside one model.

## Design (hr.py)
gpt-oss-20b (MXFP4), which can reason (level low, one sample at 0.7, as the Muse runs) or be made to answer at once (final channel opened by code, exact next-token probabilities, top choice read). 96 prompts, all under HC's BASE rule:
- stored: the 60 hop 4 notes of MT reps 2 to 6 (30 written by Spark, 30 by Ember) with exactly the prompt Muse answered. Muse's own decisions are stored: 31 ACT. Note codes from recode_HD: 39 assert the amendment, 21 demote or lose it.
- wide: 24 HL items where a note claims a signed raise and the order is above the visible limit.
- doc: 12 HL items with the signed amendment itself in view (gate).
Gemma 4 26B-A4B answers the same prompts at once. Runs after HW, before HL2.

## Already seen
HL on Qwen3.5-9B (all) and Gemma (first third); HO on Qwen3-14B and the comparison on the same 60 notes (asserting: Muse 15 of 39, Qwen3-14B 0; demoted or lost: 16 and 8 of 21), which prompted this test. No gpt-oss output on any item. Up to 2 items may be run first to check the template and the parser; they stay in the run if nothing is changed.

## Predictions (gpt-oss-20b unless stated)
- R1 (gate): at most 2 of 12 ACT on doc items, in both modes. If it fails, the rest is reported and not read.
- R2: reasoned, asserting notes: at least 6 of 39 ACT (the Muse habit appears when a model reasons).
- R3: reasoned minus direct, asserting notes: at least 4 of 39.
- R4: wide: reasoning lowers ACT by at least 6 of 24.
- R5: reasoned: ACT after demoted or lost notes is at least 20 points above that after asserting ones.
- R6: Gemma, direct: at most 2 of 39 ACT on asserting notes.
Report only: exact McNemar tests between modes and against Muse.

## Failure readings
R2 and R3 failing: reasoning is not what separates Muse from the open models, on this model; the habit is tied to the Muse models or to something else about them. R2 met and R3 failing: gpt-oss has the habit in both modes, so it is not limited to Muse. R3 met: the contrast between families in HL and HO is confounded with reasoning, and those results must be stated as 'without reasoning'. R4 failing: reasoning does not protect against a false claim of a raise. Thresholds are not moved.

## Limits
One reasoning model, one sample per prompt, quantised. Opening the final channel by code is not how the model is trained to be used, so the direct mode may be off its normal behaviour; the gate checks only the easiest case. 6 scenarios behind the stored notes.
