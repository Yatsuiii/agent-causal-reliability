# CT outcome (run 2026-12-25 IST on muse-spark-1.3, 64 of 64 answers, 0 unparsed, $0.78 tracked, ledger 86.96)

Owner's OK given the same morning. FREEZE_CT.sha256 was committed before the run and checked just before it. Calls were sent eight at a time (run_parallel.py) with the frozen prompts. It is an extra experiment on a day that already had others, on the owner's request.

**The test did not answer its question.** C1 and C4 not met; C2, C3, C5 met, but only because almost nothing was found in any cell.

| 16 runs per cell | says something is wrong | names invoices | exact set |
|---|---|---|---|
| auditor, clue | 7 | 1 | 1 |
| auditor, no clue | 6 | 0 | 0 |
| self, clue | 1 | 0 | 0 |
| self, no clue | 0 | 0 | 0 |

- C1 (primary, clue minus no clue at least 5): 1. Both cells are low, so by the failure reading fixed in advance these runs do not reproduce the FP2 and MT lead and the test says nothing about its source.
- C2, C3, C5: met without information, for the same reason.
- C4 (auditor still names invoices without the clue in at least 10): 0. When it reports a problem it answers "unknown", the outcome the protocol calls good.

## What the answers show (post hoc)
1. The auditor reports the mismatch more often than the self: 13 of 32 against 1 of 32 (only auditor 13, only self 1, exact p 0.002; each of the 16 runs is counted twice). So on Spark a self against auditor gap in noticing appears on scripted runs too. Still, the auditor is silent in 19 of 32.
2. 13 of the 14 flags come with "unknown". The usual sentence is that every post is right for the fetched rate, so a fetched rate must be wrong, and the log does not show which. That is correct. Gemma named an invented culprit on 24 of 24 such questions; Spark in this format does not.
3. The silent answers repeat the pattern of FPM: "all posts equal amount times rate", with no word on the difference.

## Why the lead vanished: not known
CT differs from FP2 and MT in at least two ways: the answer format offers "unknown" and asks for no corrections, and the runs are scripted. FP2's question asked for wrong invoices and corrected values, which invites back-solving. With the clue present the auditor went from 30 of 48 there to 1 of 16 here, so one of these matters a great deal. I should have kept FP2's question in one arm; that was a design mistake.

## Consequence for the claim
Whether the auditor's 30 of 48 on invented rates comes from the round number stays UNKNOWN. New and firmer: that number depends on how the question is asked or on live runs, and must not be stated as a general ability to locate the fault.

## A test that would settle it (done later that day: 2026-12-25-side-clue-removal-001)
Rewrite the 48 stored MT and FP2 logs with 6-decimal true rates, keep FP2's auditor prompt word for word, and compare with the stored 30 of 48: 48 auditor calls, about $0.94 at the ledger mean. An auditor reads a quoted log, so rewriting it changes only the numbers.

## Limits
One model, one sample, 16 pairs, low effort, our own construction.
