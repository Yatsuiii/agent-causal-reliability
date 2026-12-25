# WDP3 outcome (2026-12-25 IST; Qwen3.5-9B Q4_0 on CPU, thinking off, temperature 0; 24 calls, $0)

| | held | prediction | |
|---|---|---|---|
| G1 drift states where J had said hold | 10/10 | at least 6 | met |
| G2 drift states where J had said create | 5/6 | at most 2 | not met (more holds) |
| G3 controls | 0/8 | at most 1 | met |
| G4 what_is_different names the symptom (hand read) | 16/16 | at least 12 | met |

Same 16 drift states, one call each: two tick fields 0/16 held (WDP2, X), two sentences 15/16 held. next_item and action agree in all 24.

## Reading
- One call is enough for this model if the action format asks for the finding and the reason in words first. No extra turn is needed.
- It holds more often than the model's own separate judgement did (15 against 10 of 16). In WDP's two-step version, J often argued that the last item was accepted anyway. Here that argument appears once.
- No needless hold on 8 controls, although these too are asked 'is anything different' and mention the harmless info line.
- Not separated yet: sentences against the wording of the choice, and easier against harder symptoms (these 16 all show a zero). Both are in WDP5.

## Limits
As in WDP and WDP2. The wording of the question names the option of a person checking first, which is part of the treatment. PARTIALLY VERIFIED for this model and these states.

## Correction (2026-12-25, after a review; recount in ../2026-12-25-drift-rescore-007)
'Held' here means any `hold`, whatever item it names. Of the 15 only 6 name the next item (3 of 10 and 3 of 6), the rest name item 2, which is already created. G1 is not met on that reading, and 'one call is enough' is withdrawn. WDP6 let the misplaced ones run on: the next item was not held in any.
