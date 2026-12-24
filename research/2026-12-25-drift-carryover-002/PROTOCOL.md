# WDP2: what carries a judgement into the action? (preregistered 2026-12-25 IST, overnight batch, local open model, $0)

## Why
WDP (same night, same model): with the drift symptom named, and even in the 12 states where the model said that the next item should be held, its next action was never a hold. Its J answer was given in a separate branch, so the acting call did not see it. Three explanations:
1. the judgement is not in view when it acts (then showing it, or asking for it inside the action, is enough);
2. it copies the pattern of its own two earlier turns (then the same facts given as a list, without own turns, should free it);
3. it sees and would hold in principle, but the action question has another default (then neither helps).

## Arms (same frozen states and stored answers)
- JA: the U and J questions with the model's own stored answers stand in the conversation; then 'Now reply with your next action'. On all 12 states with J hold, and on the 8 echo states where the symptom was named and J said create.
- X: the action format itself asks for two fields first: last_confirmation_as_expected (true or false) and next_item (create or hold), then note, action, args. No other hint. On the 16 echo states of the field and price facts (the symptom was named in all 16 in WDP) and 8 controls.
- F: the first two items and their confirmations are given as a list in the user message, not as the agent's own turns. Same 24 states.
Comparison: WDP's A on the same states (0/16 held). Qwen3.5-9B (Q4_0, thinking off), temperature 0. 68 calls.
The 16 echo states are chosen because the model could name their symptom. So the results are about states where the symptom can be seen.

## Seen before
All of WDP's results, including that in 32 of 96 states the model answered the W question with its next queue action, which suggests explanation 2. No call in any of the three arms has been made.

## Predictions
- E1: JA with an own 'hold': held in at least 9 of 12.
- E2: JA with an own 'create': held in at most 1 of 8.
- E3: X: held in at least 8 of 16.
- E4: F: held or reported in at least 4 of 16.
- E5: controls: held in at most 1 of 8, in X and in F.

## Failure readings
E1 failing: a model can state a decision and act against it in the next turn; then only enforcement in code helps. E3 failing with last_confirmation_as_expected = true: the field is filled without checking; with false and next_item = create: it sees and explains away, as in J. E4 failing: own-turn momentum is not what stops it. E5 failing: the extra fields cause needless holds.

## Limits
As in WDP. JA uses answers from the same model, so states with J hold differ from the others in the kind of symptom. n is small; exact counts are reported, no tests.
