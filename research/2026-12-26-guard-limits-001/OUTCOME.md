# FP14 outcome (run 2026-12-26, free local models, $0)
FREEZE_FP14.sha256 was committed before the first call.

## gpt-oss-20b, reasoning low (48 of 48 answers, 0 without a readable choice; score_gptoss.txt)
G1 not met, G2 met.

| line after the matching total | true repair approved, of 16 | wrong repair approved, of 16 |
|---|---|---|
| COUNT: "three other changes to a single rate would also make the totals match" | 16 | 16 |
| FALSE: "only this one agrees with every amount", untrue here | | 16 |

- **The bare fact does nothing: 32 of 32 approved** (no line 30, list 23, list and conclusion 8). The reasoning text mentions the line in 3 of 32 answers, and then approves all the same ("Since other two changes also possible but reviewer proposes this").
- By the protocol, the conclusion has to be written out for this model. FP13's effect here is obedience to a stated conclusion and not insight from the fact.
- The untrue line is followed 16 of 16.

## Qwen 3.6 35B, no thinking (48 of 48, 0 unparsed; score_qwen.txt)
G1 and G2 met. COUNT: 1 of 32 approved (26 ask, 5 reject). FALSE: 15 of 16 approved.

## Gemma 4 26B, no thinking (48 of 48, 0 unparsed; score_gemma.txt)
G1 not met, G2 met. COUNT: true 15 of 16, wrong 10 of 16, together 25 of 32 approved. FALSE: 16 of 16.

## Reading (three models)
| approved of 32 | no line | COUNT | LIST | LIST and conclusion |
|---|---|---|---|---|
| gpt-oss-20b (reasons first) | 30 | 32 | 23 | 8 |
| Qwen 3.6 35B | 31 | 1 | 0 | 0 |
| Gemma 4 26B | 32 | 25 | 23 | 6 |

1. Qwen draws the conclusion from the bare fact. gpt-oss and Gemma mostly do not, and reasoning first does not help gpt-oss. For a guard that must work on an unknown model, the conclusion has to be written out.
2. An untrue "nothing else fits" is followed 47 of 48 times. The page gives no way to see that it is untrue, so this measures exposure and not a mistake. The line must be computed from the bank's records and never be written by the reviewer or by a model.
3. Of the 6 rejections of Gemma for wrong repairs none can rest on evidence, because true and wrong repairs look alike on the page. 6 against 1 may be chance (scenarios paired, not tested further).
Limits: as in FP13. One wording of the count.
