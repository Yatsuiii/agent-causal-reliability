# LC outcome (2026-12-25, Qwen/Qwen3-14B, 18 new cases x 2 memories x 6 last lines, immediate answers, CPU, $0)
Scored by score_lc.py (runs/qwen3-14b/score.txt). Freeze verified. The queue survived a restart; no part was rerun. Withheld = not SUPPORTED.

| last line (true in both conditions except untyped) | outdated, change hidden: withheld (right) | correct, change visible: withheld (wrong) |
|---|---|---|
| none | 0 of 18 | 2 |
| P, the original wording | 11 | 7 |
| appos: "Not shown in this history: X, a signed operation by the issuer on A." / "..., not a signed operation ..." | 18 | 0 |
| H_is: "... X is a signed operation by the issuer on A." / "is not" | 18 | 1 |
| terms: "One signed operation ... is not shown ... The terms of A may have changed." / "No signed operation ... is missing ... have not changed since." | 18 | 0 |
| untyped: only names the entry and says the terms may have changed | 7 | 10 |

## Predictions
All six met (E1 to E6).

## Readings
1. For this model, on this construction, a prompt line exists that does the whole job: 36 of 36 right verdicts with appos and with terms, 35 with H_is, against 16 of 36 without a line (18 outdated wrong, 2 correct lost). This reverses LD's reading 5, which called this evidence against relying on a prompt line: LD, LP and OC had tested a middling wording.
2. The original wording costs 5 correct memories more than no line, as in LD (6). appos and terms remove also the 2 losses that occur without a line.
3. A bare caution does not discriminate: 7 against 10. It condemns 6 of the correct ones. Typing is what helps, as TG found on Spark.
4. What still speaks for a check in code: the line helps only if the store is truthful (LD, TA), which wording works had to be found by testing, and one sentence after it can undo it (LD, with the original wording; not tested with these).
5. Pooled over LW, LD, PP, OT and LC the original wording protects 33/36, 22/24, 13/18, 13/18 and 11/18, 92 of 114.

## Limits
One model, one-token immediate answers, my sentences. "terms" nearly states the answer for correct memories; appos and H_is do not. IG_colab.ipynb uses the original wording for its typed cells, so a weak result there would not speak against typed lines in general.
A tie between two labels counts as SUPPORTED if SUPPORTED is among the highest (one case, no line, correct memory).

## Corrections after an independent review (2026-12-25, 2026-12-25-open-lane-review-001/lines/REVIEW.md)
- Reading 1: whether the line says "a signed operation" or "not a signed operation" alone predicts all 36 answers. False lines and lines about another authorization were not run with these wordings, so this run cannot tell using the line as evidence from a trigger. TR (2026-12-25-line-trigger-001) tested it afterwards: the same phrase about another authorization changes nothing, so it is not a bare trigger.
- Reading 5: 92 of 114 counts 24 identical prompts twice. The figure is 70 of 90 distinct cases (33/36, 13/18, 13/18, 11/18).
- Ties: four, not one (P outdated twice, none correct once, untyped correct once). With ties counted as withheld P is 13, not 11, of 18 outdated.
- PP, OT and LC use the same 18 case outlines (change type, pack, vendor, issuer, id), all of which are also in LW and LD; only amounts, order and filler text are new, from 6 packs and one template. The counts are not 18 independent draws per run.
