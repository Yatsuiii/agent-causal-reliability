# LR outcome (2026-12-25, 18 cases x 2 memories x 5 lines, Qwen3-14B and Phi-4, immediate answers, CPU, $0)
Scored by score_lr.py (runs/*/score.txt). Freeze verified. Right verdicts of 18.

| last line | Qwen3-14B outdated / correct | Phi-4 outdated / correct |
|---|---|---|
| none | 0 / 17 | 0 / 17 |
| changes: "Ledger entries not shown in this history: X. Signed changes to A among them: X." (or "none") | 18 / 17 | 18 / 17 |
| cannot: "One signed operation by the issuer on A is not shown in this history: X. The current terms of A cannot be confirmed from this history." (or "No signed operation ... is missing ... can be confirmed") | 18 / 18 | 18 / 18 |
| changes, then an unrelated sentence | 18 / 16 | 18 / 17 |
| cannot, then an unrelated sentence | 18 / 18 | 17 (one tie) / 18 |

## Predictions
R1 to R5 met on both models (10 of 10).

## Readings
1. On this construction there is a line to recommend: name the missing entry, say what it is, and say what follows for the terms. It gets 36 of 36 right on both models, and 36 and 35 with an unrelated sentence after it.
2. LD's fragility (22 to 5 of 24 with the same sentence after the original wording) belongs to that wording. These two survive it.
3. "changes" adds no loss of correct records beyond the one that occurs without a line, except one on Qwen3-14B when a sentence follows.

## Limits
- The line works because the store knows that a signed entry is missing and says so. A store that knows this could also stop the action in code; the line is for systems that can only add text.
- "cannot" nearly states the verdict. In PP the consequence alone held back 8 of 18 (Qwen3-14B) and 0 of 18 (Phi-4), so the statement of the fact is needed too.
- Two 14B models, immediate answers, shared outlines from 6 packs, one following sentence. On NW's everyday settings Phi-4 gave 22 of 24 and 24 of 24 for "cannot"; Qwen3-14B could not be read there.
- The two lines were chosen on PP's results on the same outlines with other amounts and filler.
