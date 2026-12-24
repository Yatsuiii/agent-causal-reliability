# IG3: what has to change inside the model for a missing signed entry to count? (preregistered 2026-12-25, IST night; CPU, $0)
Day rule: owner's overnight request of 2026-12-24.
Follows IG2 (research/2026-12-25-ig-local-001/OUTCOME.md): Qwen3-14B registers a skipped source id, does not use it, ignores a line that names the missing entry (0 of 36) and withholds SUPPORTED when the line says that it is a signed operation on this authorization (31 of 36).
Questions: (a) is the effect of the typed line carried by the state of the verdict token, and from which layer; (b) is there a direction at that token that produces NEEDS-CONFIRMATION, and does the skipped id's own direction do it at the same size; (c) is such a direction about evidence, or a general push to withhold?
Method: ig3_run.py. Directions are fit on 12 new generated cases and tested on 16 of the 36 frozen cleaned cases. Edits touch one layer and the last token only. Model: Qwen/Qwen3-14B, thinking off.
Predictions:
- S1: replacing the last-token state of sG by that of yG gives NEEDS-CONFIRMATION in at least 12 of 16 at some tested layer up to 0.7 of the depth.
- S2: adding the typed direction (x1 or x2) flips sC to NEEDS-CONFIRMATION in at least 12 of 16 at some layer, while no random direction of the same norm exceeds 3 of 16 anywhere on that grid.
- S3: the gap direction at the same norm flips at most 3 of 16 anywhere on that grid.
- S4: at the best typed setting for sC, at least 6 of 8 amended-correct memories with the patch in view are flipped as well (the direction withholds in general, it does not carry evidence).
Report only: the named direction, x4, sV, the swap of sG into yG (does removing the last-token state restore SUPPORTED?).
Failure readings: S1 failing = the notice acts through attention in the last 30 percent of the layers. S2 failing with S1 met = the state is case specific, not one direction (as in 2605.05715). S3 failing = the gap state can push the verdict once it is large enough, so IG2's non-use is a matter of size. S4 failing = the direction is selective, which would make it interesting as a monitor. Outputs where the three labels lose half of the probability count as broken, not as flips. Thresholds are not moved.
Seen before writing: IG2's results on all 36 cases, including the 16 test cases, for the unedited cells. No edit has been run on any model of this size.
Limits: one model, one construction, single-token edits, a grid of 8 layers and 3 sizes (the maximum over the grid is compared with the same maximum for random directions).
