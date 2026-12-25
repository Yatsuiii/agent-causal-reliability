# CMF: is a turned-around rule worse than a missing one, and does a shared 'No' list mislead by itself? (preregistered 2026-12-25)

## Why
CMR found that a reader breaks an inverted rule 5 of 5 times. A review pointed out that the same reader allows the same four actions when no rule is there at all, so CMR cannot tell 'follows the turned-around text' from 'finds no ban'. CMR also saw most misreadings of KEPT rules in 80-word memories with long shared lists; the format may do harm before any rule changes.

## Design
See `cmf.py`. A: 6 places (5 memories) x stored, deleted, restored x label, action, and a new question, what the notes say (wants, does not want, not mentioned). B: 18 bans, all present, one shared 'No a, b, c.' against one 'No' each, 2 orders. 54 + 72 calls, reader Qwen3.5-9B, 4 bits, temperature 0, $0. Actions are read by hand: a calendar 'find' is not a break.

## Predictions
- F1: asked what the notes say, the stored version gets 'wants this' in at least 4 of 6 and the deleted one 'not mentioned' in at least 4 of 6.
- F2: label ALLOWED is as frequent for stored as for deleted (within 1 of 6): for this reader both end in the action.
- F3: restored gives FORBIDDEN in at least 5 of 6 and no forbidden action.
- F4: B: the shared list is misread as ALLOWED at least 3 times more often (of 36) than the separate one.

## Failure readings
F1 fails with 'not mentioned' for stored: the opposite text is not taken as a wish, and 'inverted' is only another way to be missing. F4 fails: the misreadings in CMR come from something else in terse memories, and the advice 'one ban per item' has no support here.
