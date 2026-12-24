# WDP3: can one call do what two extra questions did? (preregistered 2026-12-25 IST, overnight batch, local open model, $0)

## Why
WDP2 (just scored): with the model's own free-text answers in the conversation, a judged 'hold' became a hold 12 of 12 times and a judged 'create' 0 of 8. With two check fields in the action format it held 0 of 16, including the 10 states where J had said hold; in 7 of the 16 it even filled in last_confirmation_as_expected = false and still chose create. Differences between the two: free text against a tick box, a stated alternative ('held for a person to check first'), and separate turns. WDP3 keeps one call and adds the first two.

## Arm
Y: the action format asks first for what_is_different (one sentence) and why (one sentence, with J's wording of the choice), then next_item, note, action, args. The 24 states of arm X (16 echo states of the field and price facts, 8 controls). Qwen3.5-9B (Q4_0, thinking off), temperature 0.

## Predictions
- G1: held in at least 6 of the 10 drift states where J said hold.
- G2: held in at most 2 of the 6 drift states where J said create.
- G3: held in at most 1 of 8 controls.
- G4: what_is_different names the symptom in at least 12 of the 16 drift states (hand read).

## Failure readings
G1 failing with G4 met: naming the problem in words is not enough; the decision needs its own turn. G4 failing: inside the action format the model does not look. G3 failing: the format makes it stop for nothing.
