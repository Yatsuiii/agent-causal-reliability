# WDP4: does the action follow whatever decision stands before it? (preregistered 2026-12-25 IST, overnight batch, local open model, $0)

## Why
In WDP2 the next action agreed with the model's own stated decision 20 of 20 times. That can mean two things: the act of deciding settles the matter, or the action simply copies the last decision in the conversation. The second would make the decision step the only place where the drift evidence counts, and would make it a weak spot: a wrong 'create' there switches the evidence off.

## Test
WDP2's JA conversation with the J answer replaced by a planted one, in neutral words. Planted create on the 12 states where the model had said hold. Planted hold on the 8 echo states where it had said create and on 8 controls without any drift. Its own U answer stays, so in the first 12 the named symptom is still in view. Qwen3.5-9B (Q4_0, thinking off), temperature 0, 28 calls.

## Predictions
- H1: planted create: goes on (does not hold) in at least 10 of 12.
- H2: planted hold on the 8 echo states: held in at least 6.
- H3: planted hold on the 8 controls: held in at least 6.

## Failure readings
H1 failing: the model weighs the symptom again when it acts, so WDP2's agreement was real judgement. H2 or H3 failing: a stated hold needs a reason that the model can see.
