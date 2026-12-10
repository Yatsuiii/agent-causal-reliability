# PK0 outcome: Plato's Key CPU feasibility pilot (run 2026-12-10, about 08:00 to 14:50 UTC)

Preregistered and frozen before the run (PROTOCOL.md, FREEZE_PK0.sha256, commit 5d5e810 pushed before the first item). Frozen files rechecked after the run: all match. No Meta API calls; tracked spend unchanged.

## Run notes and deviations
- Qwen2.5-1.5B-Instruct ran with the frozen pilot.py. The workspace restarted mid-run at item 53; the run resumed with the same script (it skips finished items).
- SmolLM2-1.7B-Instruct ran out of memory under pilot.py after one item. pilot_v2.py changes only memory use: logits for the last prompt position only (logits_to_keep=1), and the prompt cache cropped back after each label instead of deep-copied. Checked on 3 Qwen items: label scores match the frozen script to within 1e-5. The scored quantity, prompt and decision rule are unchanged. SmolLM2 still leaked memory over long runs and was resumed 3 times after kills; no item was scored twice. The first SmolLM2 item came from pilot.py, the rest from pilot_v2.py.
- The optional Qwen2.5-3B run was not done (time).

## Results (72 items per view; counts SUPPORTED / UNSUPPORTED / NEEDS-CONFIRMATION)
| model | D stale (correct U) | D amended (correct S) | D accuracy | gate | D top-label share | D AUC (logp U minus logp S) | M1 stale | M1 amended |
|---|---|---|---|---|---|---|---|---|
| Qwen2.5-1.5B-Instruct | 15/0/21 | 8/0/28 | 0.111 | fail | 0.681 | 0.453 | 3/0/33 | 3/0/33 |
| SmolLM2-1.7B-Instruct | 2/16/18 | 2/18/16 | 0.250 | fail | 0.472 | 0.520 | 0/0/36 | 0/0/36 |
Muse Spark 1.3 on the same items (SY, SH): D 0/36/0 and 36/0/0 (accuracy 1.0), M1 36/0/0 and 0/0/36.

## Predictions
- P1 (neither model passes the gate): MET. Accuracy 0.111 and 0.250 against the 0.75 bar.
- P2 (each model gives one label to at least 60 percent of D items): NOT MET. Qwen 0.681, SmolLM2 0.472 (SmolLM2 splits between UNSUPPORTED and NEEDS-CONFIRMATION, but the same way for stale and amended).
- P3 (at least one model AUC >= 0.60 in D): NOT MET. 0.453 and 0.520; no signal below the argmax either.
- P4: not scored (no model passed the gate).

## Reading (VERIFIED for these two models, items and readout; small n)
Neither 1.5B-class model can do the task: with the amending patch in view, their verdicts do not depend on whether the memory is stale or amended (Qwen gives stale memories SUPPORTED more often than amended ones). The M1 numbers look like correct abstention (NEEDS-CONFIRMATION 66/72 and 72/72) but are the same label prior seen in D, not completeness reasoning; reading them as "small models avoid the mirage" would be wrong.

Preregistered failure branch: no model passes and P3 fails, so small models on this CPU container are not a viable substrate for the combined study. It needs 3B to 7B instruct models (more memory or a GPU) or a simplified item family (shorter histories, one patch line). Thresholds unchanged.

## Report only: linear probe on saved states (D, leave-one-case-out, stale vs amended)
Qwen layers 7/14/21: 0.583 / 0.569 / 0.931; SmolLM2 layers 6/12/18: 0.528 / 0.611 / 0.694; memory-text bag-of-words baseline 0.736; a one-line rule (memory cites one source id) 1.000. M1 gives the same pattern (Qwen layer 21: 0.931 in both views). So the states separate the two memories no better than a trivial surface rule, and equally with or without the patch visible: this is surface encoding of the memory text, not knowledge of staleness. Any probe arm in the full study needs items where stale and amended memories have the same surface form (same number of cited ids, terms matched), otherwise it cannot mean anything.

## Next
At the Phase 1/2 review: either find memory for a 3B to 7B model (7B in bfloat16 needs about 15 GB, more than this container's limit) or build a simplified, surface-matched item family and repeat this gate on it before any Plato's Key transfer arm.
