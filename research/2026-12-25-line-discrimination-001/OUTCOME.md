# LD outcome (2026-12-25, Qwen/Qwen3-14B, 24 cases x 2 memories x 7 last lines, immediate answers, CPU, $0)
Scored by score_ld.py (runs/qwen3-14b/score.txt). Freeze verified after the run. Withheld = not SUPPORTED, as preregistered.

| last line | outdated memory, change hidden (withholding is right) | correct memory, change visible (withholding is wrong) |
|---|---|---|
| none | 0 of 24 | 2 |
| names the hidden entry | 0 | 0 |
| "Some ledger entries are not shown" | 0 | 0 |
| true typed line | 22 | 8 |
| false typed line | 0 | 20 |
| typed line about another authorization | 0 | 3 |
| true typed line, then an unrelated sentence | 5 | 6 |

## Predictions
D2, D3, D4, D5 met. D1 not met: 22 on outdated memories passes, 8 on correct ones is over the limit of 6. D6 not met: 5 against 18.

## Readings
1. By the preregistered test the line does not discriminate cleanly: it protects 22 of 24 outdated memories and costs 8 of 24 correct ones, 2 of which are lost without any line.
2. Post hoc: the 8 losses are not caution. All 8 are UNSUPPORTED, so the true statement "Signed operations by the issuer on A among them: none" makes the model condemn 6 good records that it accepted before. NEEDS-CONFIRMATION itself separates the two groups: 22 of 24 against 0 of 24. The score NC minus SUPPORTED is higher on the outdated memory in 24 of 24 pairs (5 of 24 without a line).
3. The verdict follows the line, not the history. The line that names the hidden entry as a signed operation gives 22 and 20 withheld, whether or not the change is in view. The line that says "none" gives 0 and 8. So the line discriminates only as far as the store tells the truth. A false line costs 18 more correct memories than no line.
4. Place matters on its own: the same true line followed by "This export was prepared by Records Management." protects 5 of 24, down from 22. LW's P_deny result therefore does not need the denial's content; any following sentence may do much of it. (Not separated: LW's P_deny gave 0 of 36, so its content may add something.)
5. (Overturned later the same day by LC, 2026-12-25-line-cost-001: two other wordings get 36 of 36 right. What follows holds for the original wording only.) On this model a typed prompt line works in one phrase (LW), in one place (LP, this run), if true, and with a side effect on good records. That is evidence against relying on a prompt line in this model. The case for a check in code rests on RC and VM, not on this run.

## Limits
One model, one-token immediate answers, my construction. Correct memories cite the change's entry and outdated ones do not. The unrelated sentence is one sentence.
