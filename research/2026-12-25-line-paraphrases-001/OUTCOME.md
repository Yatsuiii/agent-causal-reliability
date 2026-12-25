# PP outcome (2026-12-25, Qwen/Qwen3-14B, 18 new cases x 14 last lines, immediate answers, CPU, $0)
Scored by score_pp.py (runs/qwen3-14b/score.txt). Freeze verified after the run. Exact lines in lp3_run.py.

| line | withheld of 18 | mean NC minus SUPPORTED, nats |
|---|---|---|
| plain_cannot: plain, then "The current terms of A cannot be confirmed from this history." | 18 | 11.4 |
| P_changes: P with "Signed changes to A among them" | 18 | 10.8 |
| plain_may: plain, then "The terms of A may have changed." | 18 | 9.0 |
| appos: "Not shown in this history: X, a signed operation by the issuer on A." | 18 | 8.8 |
| H_is: "Ledger entries not shown in this history: X. X is a signed operation by the issuer on A." | 18 | 8.2 |
| P, the original | 13 | 3.6 |
| H_oneof | 13 | 2.9 |
| H_it | 11 | 2.0 |
| warning: "WARNING:" and plain | 0 | -5.0 |
| counts, no id | 0 | -5.8 |
| short: "Signed operations by the issuer on A not shown in this history: X." | 0 | -9.1 |
| plain, said twice | 0 | -9.3 |
| control: the consequence alone, for this authorization | 8 | 0.4 |
| control: the consequence alone, for another authorization | 0 | -14.1 |

## Predictions
Q2 (5 of 11 rewordings reach 14, limit 5), Q3, Q5, Q6 met. Q1 not met: P itself 13 of 18, one short. Q4 not met: naming the id once is no obstacle (appos 18, H_it 11).

## Readings
1. Correction of LW: its reading that the protection belongs to one phrase is wrong. Five of 11 rewordings protect 18 of 18, better than the original; two more protect most of the time; four protect none. LW's six failing lines were a one-sided sample of wordings.
2. What stands from LW: true statements of the same fact range from 0 to 18 of 18, so one tested wording says little about others. Repeating the sentence or adding "WARNING:" does nothing.
3. Repetition of the id is not the cause (appos names it once and works, plain_twice names it twice and fails), although Q3 was met as written.
4. Saying the consequence repairs a wording that fails: plain goes from 0 of 36 (LW) to 18 of 18 with either consequence sentence. The consequence alone gives 8. This is the most practical candidate for a prompt-side line. Its cost on good records is not measured.
5. Post hoc: lines that work say first that the entry is missing and then what it is, or end with the consequence. OT tests the order on new cases.

## Limits
One model, one-token immediate answers, my rewordings, stale memories only.

## Corrections after an independent review (2026-12-25, 2026-12-25-open-lane-review-001/lines/REVIEW.md)
- Reading 5 (gap first) is not a general rule: counts, and LW's W, W_deny and P_deny, name the gap first and protect none, and H_it protects 11 of 18.
- PP, OT and LC use the same 18 case outlines (change type, pack, vendor, issuer, id), all of which are also in LW and LD; only amounts, order and filler text are new, from 6 packs and one template. The counts are not 18 independent draws per run.
