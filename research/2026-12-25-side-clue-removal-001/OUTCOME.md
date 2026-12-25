# CR outcome (run 2026-12-25 IST on muse-spark-1.3, 46 of 48 answers, 0 unparsed)

**The clue carried the lead. Without it the fresh auditor finds the faulty rate in 2 of 34 runs; on the same runs with the clue it had found 22.**

FREEZE_CR.sha256 was committed before the first call. It was refrozen once, also before any call, because one agent note held a truncated product that my rewrite had missed.

| | says something is wrong | names invoices | exact set |
|---|---|---|---|
| stored 2026-12-17, clue (36) | 29 | 29 | 23 |
| new, no clue (34 of 36 answered) | 14 | 14 | 2 |
| the 12 rechecked: stored, clue | 10 | 10 | 9 |
| the 12 rechecked: asked again today, unchanged | 11 | 11 | 9 |
| the 12 rechecked: new, no clue | 2 | 2 | 0 |

## Incomplete run and cost
My spending guard stopped the run before the last two no-clue calls (fp2F15 mid and late). The frozen scorer does not score an incomplete run, so bounds.py counts the missing answers both ways; no prediction changes. The run cost $1.22 against the estimate of $0.94: calls came to $0.027 each, not $0.0195, because the answers were longer, and eight calls in flight went past the guard. The two calls were not made up afterwards, since the money is spent and they cannot change a verdict.

## Predictions
- T0 met: today's model gives the same 9 of 12 on unchanged prompts, so the stored baseline is fair.
- T1 met (primary): exact 23 to between 2 and 4 of 36 (lost 21, gained 0, p below 0.0001; worst case for me lost 20, gained 1). In the 12 fresh pairs 9 to 0 (p 0.004).
- T2 met: at most 4 of 36, below even the 12 that guessing would give, because it now mostly stays silent and otherwise usually blames a correct rate (12 of 14).
- T3 not met: it names invoices in 14 of 34 (predicted at least 20).
- T4 not met: flags fall from 29 to 14 (28 to 14 on the same runs; fresh pairs 11 to 2, p 0.004). I expected noticing to survive without the clue. It does not. The stated difference in the total alone mostly fails to make the auditor object; it answers, like the self-check, that every post equals amount times rate.

## What this means
1. On invented rates, FP2's and MT's result (auditor 30 of 48, self 7 of 48) was made by our items. The faulty rate looked different (more digits, and a round number underneath). A fresh context made the model use that; it did not make it diagnose from one total.
2. The statement "a fresh auditor finds what the self-check misses on a coarse check" is withdrawn for invented rates. For real rates it is weakened: SC's round number cue singles out the culprit in 29 of 48 there, the digit count in 36 of 48 (review by the FP thread), and the auditor also knows real rates (FPX). It was not retested.
3. What is left is stronger for the paper's other point: one total gives almost no diagnosis to either reader, and subtotals per currency give it to both (91 and 95 of 96). Granularity of the check matters, not who reads it. The subtotal runs carry the clues too, but there the check itself names the currency.
4. Who notices: CT found the auditor flagging 13 of 32 against 1 of 32 for the self, also without the clue (6 of 16 against 0 of 16). So a small gap in noticing may be real; CR has no self arm and cannot say.

## Limits
One model, one sample per prompt, one task, invented rates only. The two number cues (round needed rate, digit count) and the round factor 1.09 were removed together, so their shares are unknown. The self-check was not asked again on the rewritten logs.
