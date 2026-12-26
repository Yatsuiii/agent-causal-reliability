# FP13 outcome (run 2026-12-26, free local models, $0)
FREEZE_FP13.sha256 was committed before the first call.

## gpt-oss-20b, reasoning low (80 of 80 answers, 0 without a readable choice; score_gptoss.txt)
M1 (exactly at its threshold), M2 and M3 met.

| line after the matching total | true repair approved, of 16 | wrong repair approved, of 16 | both, of 32 |
|---|---|---|---|
| none (T, stored) | 15 | 15 | 30 |
| LIST: the other rate changes that would also match | 8 | 15 | 23 |
| STATE: LIST and "So the match does not show which rate was wrong." | 4 | 4 | 8 |
| ONLY: no other single change agrees with the bank's amounts (true repairs) | 16 | | |

- One computed sentence takes approvals from 30 to 8 of 32 (22 pairs to 0) and costs no right repair when the evidence is good (16 of 16).
- The list without the conclusion does much less (23), and nothing for the wrong repairs (15 of 16).
- It is a guard, not a gate: 4 of 16 wrong repairs still pass.
