# FP10: a tool fault that makes the rate too low (local open models, preregistered 2026-12-25, $0)
Why: in every fault set of this lane the wrong rate was 6 to 13 percent too high. FP10 repeats the central cells of FP6 and FP7 on twins of the same 16 runs in which the wrong rate is too low by the same factor (fp10.py). ENUM, SEP and NOSEP, self and auditor, 96 answers per model, one sample, temperature 0.7, no thinking. Qwen3.6 35B and Gemma 4 26B, scored alone.
Known difference from the high version: the fits line lists the currencies that explain the new gap, and in NOSEP the currency that stands alone is chosen by the same rule, so it can differ from the high twin.

## Predictions, per model
- D1: SEP right at least 26 of 32 (high: Qwen 29, Gemma 31).
- D2: NOSEP right at most 12 of 32 (high: 10 and 5).
- D3: ENUM about its own run "cannot tell" at least 12 of 16 (high: 15 and 16).
- D4: ENUM as auditor "cannot tell" at most 8 of 16 (high: 4 and 6).

## Readings, fixed now
- All met: the readings of FP6 and FP7 do not depend on the direction of the fault. D1 or D2 not met: the separation result is limited to rates that are too high. D3 or D4 not met: the split by role is.
