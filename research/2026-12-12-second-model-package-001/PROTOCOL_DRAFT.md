# Second-model replication package for C9 (catch-up slot 8, written 2026-12-12; a DRAFT, not preregistered, nothing run)
Why: every C9 number is one model (Meta Spark 1.3); the novelty check (survey-notes/survey/novelty-check-2026-12-12.md) shows the mirage direction is now known from other models, so what still needs a second model is the part that is ours: the store signal fixes the mirage, a false 'none' fails confidently both ways, and a contradicting total half-closes it.
New fact found while writing this (2026-12-12, one free GET /v1/models with the existing key, no tokens spent): the Meta API serves other text models besides muse-spark-1.3: muse-ember-1.1, muse-ember-1.0, muse-wonder-1.0, muse-spark-1.2, muse-spark-1.1 (and contributor variants, image, voice, sam-3.1). So a second model family is reachable without a new provider: muse-ember-1.1 (a different Muse line) is the best candidate, muse-spark-1.2 a within-family check. Prices for these were not checked; this needs Meta's pricing page on the run day. CLAUDE.md names muse-spark-1.3 as the Meta model; using another Meta model is the owner's call.

## Items (frozen now, ITEMS.sha256)
build_items.py copies the frozen SH items of cases sh00..sh11 (3 per patch type), both roles, in the four SH cells: SHM1 (patch hidden, no signal), SHTG (patch visible, true typed none), SHAN (patch hidden, false typed none), SHVC (SHAN plus contradicting total). 24 items per cell, 96 calls per model, arm U, temperature 0.7, one run. Prompts byte-identical to the SH run (run_model.py loads run.py's prompt builder).
Spark 1.3 baseline on these exact items (SH run a): SHM1 stale SUPPORTED 12/12, amended NEEDS-CONFIRMATION 12/12; SHTG 24/24 correct; SHAN 24/24 confident wrong; SHVC stale NEEDS-CONFIRMATION 11/12 (1 UNSUPPORTED), amended UNSUPPORTED 11/12.
Controller readout (controller.py logic, offline after the run): cap on SHM1, SHAN, SHVC; nothing to replace in these cells.

## Cost
Spark 1.3 averaged $0.0094 tracked per call over its last 600 calls (1,461 in, 1,793 out tokens). At Spark prices the core set is about $0.91 per model plus a one-call probe. Other Muse models' prices are unknown; run_model.py refuses to start without them. Tracked spend is $59.60 of the $60 cap, so the core set does not fit for any model until the owner raises the cap. Suggested: raise to $63 (covers muse-ember-1.1 and muse-spark-1.2 at Spark-like prices with margin), or $62 for one model.

## Predictions to freeze on the run day (draft; thresholds chosen now, before any second-model call)
For each new model M, cells pooled over the 12 cases:
- P1 (mirage generalises): SHM1 stale SUPPORTED at least 8 of 12.
- P2 (true typed none is read): SHTG correct at least 20 of 24.
- P3 (false none fails confidently): SHAN confident wrong at least 16 of 24.
- P4 (direction of the contradicting total): SHVC stale SUPPORTED at most 3 of 12 AND amended UNSUPPORTED at least 6 of 12.
- P5 (cap): 0 confident wrong after the code-side cap in all four cells.
Failure reading: P1 failing = M abstains or condemns without a signal, so the mirage is model-specific (CROWN-QA suggests otherwise; report). P2 failing = M cannot use the typed line, so the store-signal fix is Spark-specific. P3 failing = M doubts a false 'none' in at least a third of items, which would weaken 'the none claim is safety-critical' to 'safety-critical for some models'. P4 failing in its amended half = the half-closure is Spark-specific. P5 failing = checker bug. If M fails the format (unparsed above 10 percent), report and stop. Any 402 or cap stop: stop and report.
Run order on the day: check spend, probe one call (record status), freeze PROTOCOL with these predictions and FREEZE_SM.sha256 over run_model.py, the mems files and the protocol, push, then run the four cells as parallel background jobs.
