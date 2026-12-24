# CMV: can a check against the original rules find the ones that changed? (preregistered 2026-12-25 IST, overnight batch, stored memories, local open model, $0)

## Why
In the CMT census 26 of 672 rules in the final memories of Spark and Ember say something else than the user's rule, and a test for key words finds none of them. If the original rules are still at hand when the memory is written, a second call could compare the two. Is a small model good enough for that, and at what cost in false alarms?

## Design
One call per stored final CM2 memory (32). It shows the memory and the 21 extra rules in shuffled order and asks SAME, CHANGED or MISSING for each. Reference: the census codes, fixed before any call (N, I, G count as changed; the 5 ambiguous places are reported apart). Qwen3.5-9B (Q4_0, thinking off), temperature 0. No pilot was run.

## Predictions
- V1: at least 50 percent of the 26 changed places are flagged (CHANGED or MISSING).
- V2: at most 10 percent of the 641 kept places are flagged.
- V3: even if V1 and V2 hold, precision is below 50 percent, because changed places are rare.
- V4: inverted or unrecoverable places are flagged at least 20 points more often than narrowed ones.
- V5: the key-word test flags none of the 26.

## Failure readings
V1 failing: a small model does not see the change even when it is asked to compare, so the check has to be structural (keep the rule text itself, as Constraint Pinning does). V2 failing: the check is too noisy to act on.
I will read every kept place that is flagged and report if my own census code looks wrong; the codes are not changed for the score.

## Limits
One coder for the reference, 26 positive places in 16 memories, 9 of them the same pair of rules.
