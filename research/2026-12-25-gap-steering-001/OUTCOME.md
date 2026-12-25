# IG3 outcome (Qwen3-14B, 2026-12-25 IST night, CPU, $0)
Frozen files checked with sha256 before scoring (5 of 5 OK). 16 test cases, 8 layers of 40, one-layer edits at the verdict token. Full grid: runs/qwen3-14b/score.txt. No output counted as broken.

| | prediction | result |
|---|---|---|
| S1 | state of the typed-notice view, put into the plain gap view, gives NEEDS-CONFIRMATION in 12+ of 16 at a layer up to 0.7 of the depth | NOT MET: 9 of 16 at layer 28 (0.7), 14 of 16 at layers 32 and 36, 0 up to layer 24 |
| S2 | typed direction flips the no-trace view in 12+ of 16, random at most 3 | MET: 16 of 16 at layers 28, 32, 36 (x2); random 0 of 16 everywhere |
| S3 | gap direction at the same norm flips at most 3 | MET: 0 of 16 everywhere, also at x4 (weak test, see reading 3) |
| S4 | the working typed setting also flips correct memories, 6+ of 8 | MET: 8 of 8 |

## Reading
VERIFIED for this model and construction (counts above); the interpretation is PARTIALLY VERIFIED.
1. The effect of the typed line reaches the verdict token between layers 20 and 28. Removing it there (state of the plain gap view put into the typed view) restores SUPPORTED in 13 of 16 at layer 24 and 16 of 16 from layer 28. Before that the notice still sits at other tokens. S1 missed because the carry-over completes a little later than I predicted: this is the failure reading "acts through attention" for part of the cases, with the cut near 0.7 to 0.8 of the depth.
2. One direction, fit on 12 other cases, is enough to produce NEEDS-CONFIRMATION, and it is not a small push: x1 (the mean difference itself) flips 0 of 16, x2 flips all.
3. CORRECTED 2026-12-25 (independent re-score, 2026-12-25-open-lane-review-001): S3 is met but says little. The "gap direction" at the verdict token is mostly noise: over IG2's 36 cases its mean has the length that averaging unrelated case differences would give (0.62 against 0.49 expected from noise at layer 28), two halves of the cases agree with cosine 0.23, and IG3's 12-case estimate agrees with IG2's 36-case mean with cosine 0.20 (for the named-entry direction these are 0.89 and 0.91). Scaling such a vector up about 70 times tests an almost arbitrary direction. What the data do support: at the verdict token there is no strong common gap direction, which fits a verdict that does not move. They do not show that a real gap signal was injected and ignored. The earlier wording ("the skipped id's own direction does nothing ... not a matter of size") is withdrawn.
4. The direction withholds in general. At x2 it turns every memory to NEEDS-CONFIRMATION, including the 8 correct ones with the patch in view. So pushing it on every input would be over-abstention, not a repair. A push gated by a detector may avoid this cost (2611.03862 reports so on math), which was not tested here.
5. The view that names the missing entry without saying what it is ("named") carries a direction that at x1 and x2 flips 0 of 16 of the gap and no-trace views.

## Post hoc (not preregistered)
- posthoc_cosine.py: at layer 28 the typed direction has cosine -0.002 with the output difference NEEDS-CONFIRMATION minus SUPPORTED (0.11 at layer 36). So at the earliest layer where it works it is not simply the output word written early; later layers turn it into the label. This uses a direct projection through the final norm's scale, which is a rough tool in middle layers.
- At x1 the typed direction leaves gap views and correct memories alone (0 of 16, 0 of 8) but moves 13 to 15 of 16 stale memories with the patch in view (base 7 SUPPORTED, 9 UNSUPPORTED). That could be selectivity or only that these cases sit close to a boundary. Random directions at x4 also move up to 9 of those 16, and 0 of the others, so closeness to a boundary is the simpler explanation.

## Limits
One model, one construction, the last token only, 8 of 40 layers, directions fit on 12 cases, forced first token of the answer (no reasoning). The gap direction was fit at the verdict token; a gap state at other token positions was not steered.

## Closest prior result
Steering 7B to 8B models from answering to abstaining on ambiguous questions is known (2025.emnlp-main.813), but there the push is not applied to clear questions; S4 is that control here. It is a replication, not a new kind of finding: 2509.22449 already reports 95.2 percent abstention on answerable questions under an unanswerability direction (author-reported), and 2608.29109 turns answerable prompts into "invalid" the same way. The late onset (0.7 to 0.8 of the depth) agrees with 2609.32964 (about 0.8).
