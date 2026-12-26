# TR on Phi-4 (2026-12-25, 18 cases x 3 rows, 342 prompts, CPU, $0)
Scored by score_tr.py (2026-12-25-line-trigger-001/runs/phi-4/score.txt). Freeze verified. Counts of 18, wordings appos / H_is. S SUPPORTED, U UNSUPPORTED, NC NEEDS-CONFIRMATION.

| last line | outdated, change hidden | correct, change visible | outdated, change visible |
|---|---|---|---|
| none | S 18 | S 18 | U 14, NC 4 |
| signed operation on this authorization | NC 16 / 17 | NC 4 / 10, S 14 / 8 | NC 9 / 11, U 8 / 6 |
| ... on another authorization | S 18 / 18 | S 18 / 18 | U 13 / 15 |
| not a signed operation on this one | (not run) | S 18 / 18 | U 12 / 14 |

Predictions: T1, T2, T3, T4, T6 met. T5 not met (4 and 10, needs 14). T7 not met: appos gives 12 and 13, H_is 14 and 15, all four needed 14.

Readings
1. No trigger here either: the phrase about another authorization changes no verdict in the first two rows (0 of 72 answers).
2. T7 missed because this model answers NEEDS-CONFIRMATION on 4 of 18 already without a line; the lines move that by at most 2. The line does not turn any of these outdated records into SUPPORTED.
3. With each row's true line Phi-4 gives the right three-way verdict on 46 (appos) and 49 (H_is) of 54 records, against 32 without a line. Qwen3-14B: 52, 51 and 32.
4. T5: when the change is in view, Phi-4 often keeps its verdict although the line reports a further hidden signed change (14 and 8 of 18 SUPPORTED). By the line's words withholding is the careful answer. So a true line about a second hidden change may be ignored by this model once it has seen one change. Qwen3-14B withholds there.
As preregistered, the joint statement for two families needed T7 here, so it is not made; T1 to T4 hold for both.
