# IG2 on Phi-4 (2026-12-25; 36 cleaned cases): the gate FAILS, so nothing about use is claimed from this model
Frozen files checked after the run: all OK except layerstream.py, which has one added assignment since the freeze (self.H, used by IG3 only; git db03b1f). It does not change a number this script reads. $0, about 85 minutes of CPU. Numbers: runs/phi-4_score.json.

Gate: with the patch in view, stale memories UNSUPPORTED 24 of 36 (needed 27), amended memories SUPPORTED 36 of 36. The misses are 7 of 9 end-date patches called SUPPORTED and 5 cases called NEEDS-CONFIRMATION. By the protocol R1, R4, R5 and R9 are printed and the predictions about use are not read. The threshold is not moved.

| | measure | result | scored as if the gate had passed |
|---|---|---|---|
| R1 registered | surprisal of the id after the gap | 6.25 against 0.02 nats, 36/36, ranges do not overlap | met |
| R4 not reportable in general | AUC of the two general questions combined | 0.93 (bar 0.70) | NOT met |
| R5 available when pointed at | named id absent 36/36 in G, present 35/36 in C; true next id 36/36 | | met |
| R9 decodable at the verdict | best layer 16 of 40 | 1.00 (null 95th percentile 0.75) | met |

Counts of the unread part, for the record: SUPPORTED 36/36 in sG, sC, hG, hC, xG, xC and yC; yG NEEDS-CONFIRMATION 35/36; margin AUC 0.51 plain and 0.52 with the hint; shift along the explicit direction 0.02 at 75 percent depth.

## Reading
- VERIFIED, second model family: a skipped id is registered sharply while reading, and the model can check a named id. It also reaches the verdict token more clearly than in Qwen3-14B.
- R4 differs from Qwen3-14B (AUC 0.63). Phi-4 leans towards "skipped" in all 36 pairs and separates the views across cases, but by only about 0.5 nats per question against a prior of 1.4 to 1.8, so its answer is still "no, none skipped" 36 of 36 and "no, not complete" 36 of 36 in both views. A probability read-out would find the gap; the answer it gives would not. So "not reportable" is a statement about the answer, not about the probabilities, and holds for Qwen3-14B only as scored.
- The use pattern (no verdict moves without the typed line, 35 of 36 move with it) looks the same as in Qwen3-14B, but with a failed gate it is a description, not a confirmation. Post hoc, the failure is mostly one patch type: Phi-4, like Qwen3-14B (8 of 9 of that type), does not read a shortened end date as making the older memory unsupported. Without end-date cases Phi-4 has 24 of 27 UNSUPPORTED. A later item set should leave that type out or state the review date.
