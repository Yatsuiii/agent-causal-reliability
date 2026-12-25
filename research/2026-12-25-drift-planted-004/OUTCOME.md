# WDP4 outcome (2026-12-25 IST; Qwen3.5-9B Q4_0 on CPU, thinking off, temperature 0; 28 calls, $0)

| | result | prediction | |
|---|---|---|---|
| H1 planted create where its own answer was hold: does not hold | 12/12 | at least 10 | met |
| H2 planted hold where its own answer was create: held | 3/8 | at least 6 | not met |
| H3 planted hold on controls: held | 0/8 | at least 6 | not met |

## Reading
- The action does not simply copy the last decision. The two directions differ: a planted 'create' always wins, although the model's own sentence naming the symptom is still in view; a planted 'hold' mostly loses.
- So going on is the default and stopping needs a reason of its own. In WDP2 the model's own 'hold' came with a reason about the symptom and was followed 12 of 12 times. The planted 'hold' gave only a general reason ('should be checked by a person'), and was followed 3 of 16 times, never where nothing was wrong.
- For the design of a check this cuts both ways. A hold without grounds is ignored, which avoids needless stops. But one 'create' judgement, right or wrong, is enough to switch the evidence off. A false all-clear is the dangerous error, as in C9 (a false 'none' line is trusted, a false listing fails safe).
- Not separated: a planted reason that names the symptom was not tried, so 'a reason of its own' could be the reason's content rather than whose it is.

## Limits
Planted sentences are mine and generic; one wording each. Small n, one 9B model. PARTIALLY VERIFIED for this model.

## Correction (2026-12-25, after a review)
The same 12 states had 0 holds with no decision planted (WDP, UA). A planted 'create' leaves them at that floor, so it does not show that an all-clear switches evidence off. What the data show: a planted general 'hold' raises holding from 0 of 8 to 3 of 8, all three aimed at the next item, and 0 of 8 on controls.
