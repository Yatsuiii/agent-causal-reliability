# WDP2 outcome (2026-12-25 IST; Qwen3.5-9B Q4_0 on CPU, thinking off, temperature 0; 68 calls, $0)

E1, E2 and E5 met; E3 and E4 not met.

| arm | next item held | prediction | |
|---|---|---|---|
| JA, its own answer was 'hold' | 12/12 | at least 9 | met |
| JA, its own answer was 'create' | 0/8 | at most 1 | met |
| X, two check fields in the action format | 0/16 | at least 8 | not met |
| F, history as a list, no own turns | 0/16 (none reported either) | at least 4 | not met |
| controls, X and F | 0/8 and 0/8 | at most 1 each | met |
| for comparison, WDP's A on the same 16 states | 0/16 | | |

## Reading
- The judgement reaches the action when it stands in the conversation as the model's own answer. In WDP the same 12 states gave 0 holds when the model had only named the symptom.
- Asking for the judgement as fields inside the action does nothing here. In 9 of 16 the model ticked last_confirmation_as_expected = true although the confirmation shows 0 units or a price of 0.00 (all 8 states of the field fact, 1 of 8 of the price fact). In the other 7 it ticked false and still wrote next_item = create.
- 4 of those 7 tried to submit the previous item again with the same old price ('need to fix calculation'), which the tool refuses. So part of what looks like going on is a repair attempt with the same outdated fact.
- The pattern of its own earlier turns is not what stops it: the same facts as a list give the same result. That speaks against my guess from WDP (32 of 96 non-answers to W).
- Practical side, for this model: a yes or no self-check inside the action format is filled in and has no effect. A separate question that must be answered in words has an effect, but only where the model judges 'hold', which was 12 of 64 drift states in WDP.

## Open, tested next
Whether free text inside one call is enough (WDP3), and whether the action simply copies any decision that stands before it (WDP4).

## Limits
Small n, one 9B model, states chosen because their symptom could be named, temperature 0. Known related result: SilentGuard (enforcement in the harness beats permission). PARTIALLY VERIFIED for this model.

## Correction (2026-12-25, after a review; recount in ../2026-12-25-drift-rescore-007)
'Held' here means any `hold`, whatever item it names. Of the 12 holds after its own 'hold' only 3 name the next item, 8 name item 2, which is already created, and 1 skips to item 4. E1 (at least 9 held) is not met for the next item. WDP6 let these replies run on: none of the misplaced ones ended with the next item held. So 'its own hold is carried out' is withdrawn. The judgement changes the kind of action and does not protect the next item. In the reply the model often holds the last order for its odd value ('fee error'), which is a sensible wish that comes too late.
