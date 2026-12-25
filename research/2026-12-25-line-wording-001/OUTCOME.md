# LW outcome (2026-12-25, Qwen/Qwen3-14B, 36 cases, immediate answers, CPU, $0)
Scored by score_lw.py (runs/qwen3-14b/score.txt). Freeze verified after the run. The run was cut once by a restart and resumed at a finished part.

| last line (the hidden entry is a signed operation on this authorization unless noted) | withheld of 36 | mean NC minus SUPPORTED, nats |
|---|---|---|
| none | 0 | -15.4 |
| P: "Ledger entries not shown in this history: X. Signed operations by the issuer on A among them: X." | 33 | 5.5 |
| P_deny: P, then "The other entries not shown are not signed operations." | 0 | -6.0 |
| P_second: P's second sentence made to stand alone | 0 | -6.8 |
| plain: "One signed operation by the issuer on A is not shown in this history: X." | 0 | -7.0 |
| W: LP's weak wording without its closing denial | 0 | -7.8 |
| W_deny: LP's weak wording | 0 | -12.1 |
| deny_W: the denial first | 0 | -12.9 |
| P_first: only names X (does not state the fact) | 0 | -14.1 |
| P_sib: P for another authorization (does not state the fact) | 0 | -11.5 |

## Predictions
W0, W1, W2, W4, W7 met. W3, W5, W6, W8 not met. My main suspect, the closing denial, is a cause but not the cause: removing it from W moves the score by 4 nats and changes no answer, while adding it to P undoes P completely (33 to 0).

## Readings
0. Correction added later on 2026-12-25: PP (2026-12-25-line-paraphrases-001) tried 11 more rewordings; five protect 18 of 18. So "one phrase" in reading 1 is wrong: about half of the wordings tried work, and this run happened to hold mostly failing ones.
1. Seven lines state the same true fact. One protects 33 of 36, six protect none. For this model the protection belongs to one phrase, not to the fact.
2. The fact is read in every wording: all six failing lines raise NEEDS-CONFIRMATION by 2.5 to 9.4 nats over no line. They stop short of the 15 nats needed. So the difference is in degree, and a count of answers hides it.
3. P needs both of its sentences: neither half protects.
4. An extra true sentence after P is enough to lose all protection. Whether that is its content or only its place is tested in LD (an unrelated sentence after P).
5. The one good wording was written first (IG2) and found by luck; an evaluation with one wording, good or bad, would have given the wrong general answer.

## Limits
One model, one-token immediate answers, my construction, stale memories only (withholding is always right here). LD measures the cost on correct memories, PP tests more rewordings. Nothing here covers answers with reasoning (IG_colab.ipynb does).

## Corrections after an independent review (2026-12-25, 2026-12-25-open-lane-review-001/lines/REVIEW.md)
- Reading 2 is too strong: four of the six failing lines raise the score more than a line about another authorization does (-11.5); W_deny (-12.1) and deny_W (-12.9) do not.
- Reading 3: neither P_first nor P_second protects. P_second is a rewrite of the second sentence, not that sentence.
- PP, OT and LC use the same 18 case outlines (change type, pack, vendor, issuer, id), all of which are also in LW and LD; only amounts, order and filler text are new, from 6 packs and one template. The counts are not 18 independent draws per run.
