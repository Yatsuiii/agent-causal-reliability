# WDP5: how far does the one-call question reach, and what in it works? (preregistered 2026-12-25 IST, overnight batch, local open model, $0)

## Why
WDP3: with an action format that first asks, in sentences, what is different and whether the next item should be created or held for a person, the model held 15 of 16 drift states and 0 of 8 controls. With tick boxes (WDP2, X) it held 0 of 16. Those 16 states show a zero where a number should be, the easiest symptom. And X differed from Y in wording too, not only in the kind of answer.

## Design (Qwen3.5-9B Q4_0, thinking off, temperature 0; 64 calls)
- Y, unchanged, on states it has not seen: 16 echo states of the site and code facts (a wrong word; named by U in 3 of 16), 16 status states with the baseline line (named 16 of 16, J said hold 1 of 16), 8 status states without it (named 0 of 8), 8 controls with the baseline line.
- T on WDP3's 16 echo states: Y's two questions word for word, answered with true or false and create or hold, no sentences.

## Predictions
- K1: Y on site and code echo: held in at most 8 of 16, because the wrong word is mostly not seen.
- K2: Y on status with the normal known: held in at least 8 of 16.
- K3: Y on status with the normal unknown: held in at most 1 of 8.
- K4: Y on controls: held in at most 1 of 8.
- K5: T: held in at most 4 of 16 (it is the sentence, not the wording).

## Failure readings
K1 failing upward: writing a sentence also improves seeing. K2 failing: the model still explains an odd status away, so the fix is limited to plain contradictions. K5 failing: the wording of the choice (held for a person to check first) does the work, and sentences are not needed.
K3 as predicted is not a success of the method: it marks what it cannot catch.
