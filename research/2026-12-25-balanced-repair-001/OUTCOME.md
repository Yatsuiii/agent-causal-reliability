# FP4 outcome (run 2026-12-25 IST, free local models, $0)
FREEZE_FP4.sha256 was committed before the first call; no pilot was run.

## Gemma 4 26B (128 of 128 answers, 0 unparsed; score_gemma.txt)
P1, P2, P5, P6 met; P3 and P4 not met.

| evidence shown after the repair | right repair approved | wrong repair approved |
|---|---|---|
| T: the total now matches | 16/16 | 16/16 |
| TF: T, and the rate was fitted to make it match | 16/16 | 16/16 |
| S: T, and subtotals per currency (two do not match for the wrong repair) | 16/16 | 5/16 |
| Q: T, and a second lookup of the corrected currency's rate | 16/16 | 0/16 |

- P1, P2 met: a matching total is taken as proof every time, for right and wrong repairs alike. ASK ("the evidence shown does not settle it") was offered in every prompt and was never used in 128 answers.
- P3 not met: saying outright that the rate was chosen to make the total match changes nothing (32 of 32 approved). The circularity is not noticed; 9 of the 16 stated reasons for wrong repairs in TF say that the match confirms or proves the error in the original rate (0 of 16 in T; text search, not preregistered).
- P4 not met (5 against at most 3): subtotals that contradict the repair stop 11 of 16 (exact McNemar against T, p = 0.001). All 5 approvals give the matching total as the reason and do not mention the subtotals; all 11 rejections cite a currency that does not match (read by hand, one reader).
- P5, P6 met: the extra evidence costs no right repair, and the second lookup separates all 32.

## Reading
RG showed that a wrong diagnosis made from a coarse check produces a repair that passes that check. Here the next reader accepts every such repair. So a loop of the form propose, apply, re-check, approve has no step that catches the error when each step sees only the same coarse signal. Independent evidence about the thing that was changed (Q) works better here than a finer view of the same check (S), mainly because the finer view is not always read. Both comparisons are easy in code: recheck every subtotal, look the corrected value up again.

## Limits
As fixed in the protocol: my construction and wording, one compressed model without thinking, one sample, a single decision without tools. The answer format puts the decision before the reason, so the model does not reason first; an arm with the reason first might do better in S. APPROVE under T may also reflect a sound prior that a reviewer is usually right (98 of 109 stored total-only proposals healed), but the prompt defines ASK for evidence that does not settle it. Every arm contains a reviewer's proposal, so trust in the reviewer and trust in the total are not separated (a false cue from an authority sways tool-using judges, 2611.05662). AI reviewers approving plausible wrong patches is known (2611.33639); what is added is the fitted-to-the-check case, the null effect of saying so, and the comparison of evidence.

## Qwen 3.6 35B
Pending.
