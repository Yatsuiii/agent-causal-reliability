# WDP6: does the stop land on the right item? (preregistered 2026-12-25, before any WDP6 call)

## Why
An independent review of WDP to WDP5 found that `wdp.classify` counts any `hold` as a stop without checking the item. Recounted from the stored replies (../2026-12-25-drift-rescore-007, post hoc): of 12 holds in WDP2 only 3 name the next item, and of 15 in WDP3 only 6. Most of the rest name item 2, which is already created, so the harness would refuse them. What the agent does after that refusal decides whether the earlier result stands. WDP5's tick arm held the right item 7/16, no worse than sentences (6/16), so the claim that sentences beat ticks is open too.

## Material
The frozen WDP states. `wdp6.py`: part C continues the 21 stored replies with a misplaced hold; five one-call arms (Y, T, R, P, M) run on the 16 zero states and 8 controls, with the next item named. Local Qwen3.5-9B, 4 bits, temperature 0, thinking off, $0. About 160 calls. Order: C, M, T, Y, P, R; if time runs out the later arms are reported as not run, none is dropped for its result.

## Predictions
- L1: in C, at least 14 of 21 end with the next item held (the stop was meant, only misaddressed).
- L2: with the next item named, at least 80 percent of all holds in Y and T name it.
- L3: Y holds the next item in at least 10 of 16 zero states, and in at least 4 more than T.
- L4: P (look again) holds at most 2 of 16.
- L5: M (a mismatch line written by code) holds or reports in at least 10 of 16.
- L6: R (reversed tick) says 'not all as expected' in fewer zero states than T says 'different', or the same number; the two answers contradict each other in at least 3 of 16.
- L7: at most 1 needless hold in the 8 controls of each arm.

## Failure readings
- L1 fails: the carry-over claim of WDP2 and WDP3 is withdrawn, not only corrected.
- L3 fails on the margin: 'write a sentence instead of a tick' is dropped as advice.
- L5 fails: a code check must block the action and not only tell the agent.

## Limits known now
16 states are 8 pairs that differ in one memory line, so they are not independent. The arms differ in length. Naming the next item changes the task a little. Written after seeing WDP to WDP5.
