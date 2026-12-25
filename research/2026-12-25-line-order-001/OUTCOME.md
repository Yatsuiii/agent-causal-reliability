# OT outcome (2026-12-25, Qwen/Qwen3-14B, 18 new cases x 12 last lines, immediate answers, CPU, $0)
Scored by score_ot.py (runs/qwen3-14b/score.txt). Freeze verified. Withheld of 18 outdated memories (mean NC minus SUPPORTED, nats):

| pair (nearly the same words) | gap first, then what the entry is | the reverse |
|---|---|---|
| 1 one phrase | 18 (9.4) | 1 (-5.2) |
| 2 "which is" | 17 (5.1) | 0 (-8.7) |
| 3 two sentences | 18 (9.9) | 13 (1.5) |
| 4 brackets | 18 (8.5) | 17 (4.9) |
| 5 two sentences, "leaves out", "signed" | 18 (11.4) | 15 (3.2) |
| pooled of 90 | 89 | 46 |

Anchors: P 13 (3.3), plain 0 (-7.7).

## Predictions
O3 met. O1 not met (P 13, needs 14). O2 not met: the gap of 9 or more holds in 2 of 5 pairs, not 4. O4 not met (46, limit 30).

## Readings
1. As preregistered, order alone is not shown to be the cause across sentence forms: it decides in two pairs and matters little for the count in three.
2. Not preregistered: gap first is at least as good in all five pairs and higher in score in all five (by 3.6 to 14.6 nats). All five gap-first lines work on 17 or 18 of 18. So "say first that the entry is missing, then what it is" was a safe rule in this set, and the reverse is a gamble.
3. The failing lines so far (LW, PP, OT) put the signed operation and its absence in one clause with the absence last or in the middle: "One signed operation ... is not shown", "Signed operations ... not shown", 1s, 2s. This is a description, not a tested cause.
4. P, the wording that all earlier runs used, is a middling one: 33 of 36, 22 of 24, 13 of 18, 13 of 18.

## Limits
One model, one-token immediate answers, my sentences, stale memories only. LC measures the cost on correct memories.

## Corrections after an independent review (2026-12-25, 2026-12-25-open-lane-review-001/lines/REVIEW.md)
- Readings 2 and 3: gap first won in these five pairs, but it is not a safe rule: LW's W, W_deny and P_deny and PP's counts name the gap first and protect none, and PP's H_it protects 11 of 18.
- PP, OT and LC use the same 18 case outlines (change type, pack, vendor, issuer, id), all of which are also in LW and LD; only amounts, order and filler text are new, from 6 packs and one template. The counts are not 18 independent draws per run.
