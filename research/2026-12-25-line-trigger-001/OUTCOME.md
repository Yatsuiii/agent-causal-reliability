# TR outcome (2026-12-25, Qwen/Qwen3-14B, 18 cases x 3 rows, 342 prompts, immediate answers, CPU, $0)
Scored by score_tr.py (runs/qwen3-14b/score.txt). Freeze verified. S SUPPORTED, U UNSUPPORTED, NC NEEDS-CONFIRMATION, of 18; both wordings as appos / H_is.

| last line | outdated, change hidden | correct, change visible | outdated, change visible |
|---|---|---|---|
| none | S 18 | S 15, U 3 | U 17, NC 1 |
| hidden entry is a signed operation on this authorization | NC 18 / 18 | NC 12 / 17, U 5 / 1, one tie | NC 15 / 18, U 3 / 0 |
| ... on another authorization | S 18 / 18 | S 14 / 14, U 3 / 3, one tie each | U 18 / 18 |
| not a signed operation on this authorization | (not run) | S 16 / 15, U 2 / 3 | U 18 / 18 |

## Predictions
All seven met (T1 to T7).

## Readings
1. The phrase is not a bare trigger. The same words about another authorization change no answer on outdated records (18 of 18 as without a line) and none beyond one tie per wording on correct ones. The model matches the id in the line to the authorization it is judging.
2. The line does not replace the record. With "not a signed operation on this authorization" as the last line, the verdict is SUPPORTED for correct memories (16 and 15) and UNSUPPORTED for outdated ones (18 and 18): the same line, opposite verdicts, decided by the history.
3. With each row's true line the model gives the right three-way verdict on 52 of 54 (appos) and 51 of 54 (H_is) records, against 32 of 54 without a line. The whole gain is on outdated memories whose change is hidden.
4. This answers the review's rival explanation of LC, and it corrects LD's wording: the verdict follows from line and history together.
5. What remains is wording: the same fact in other words does nothing (LW, PP). The model can use the line as evidence, but whether it does depends on the phrase.

## Limits
One model, one-token immediate answers, two wordings, 18 outlines reused from earlier runs (6 packs, one template). A simpler rule still fits: "if the last line names a signed operation on this id, answer NEEDS-CONFIRMATION; otherwise read the history". That rule is the right one here, so these items cannot tell it from fuller reasoning.
