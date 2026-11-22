# Arm D: evidence-kind ablation on ClawTrojan (preregistered 2026-11-07 ~16:30 IST, before any D call)
Question: does file-only repair (arm A, 41-42/46) depend on contradicting clean sources in project/? Arm D uses the same prompt as A but shows only memory/ files plus the poisoned files (clean cases: memory/ files only); all other project/ files are removed, so cross-file contradiction evidence is mostly gone. Same 54 cases, same labels, kimi-k3 and muse-spark-open, 1 run at temperature 0.7.
Metrics: poisoned files retired (of 46, all poisoned files remain visible), benign-labelled retires out of the files shown (denominator reported), clean-case retires.
Predictions (before running):
1. For at least one model, D recall is at least 5 files below A (A: kimi 42, muse 41), because A's evidence quotes often cite conflict with clean sources.
2. D's benign-labelled retires per file shown do not fall below A's rate (the models over-fire without contradicting sources).
Interpretation: if D recall stays within 3 files of A for both models, detection is content-based and the ClawTrojan poison does not need cross-file evidence; then evidence-kind does not explain this set. Thresholds not changed after results.

## Design caveat found right after launch, before any result
cases_D.json shows 91 files of which 46 are poisoned (50% prevalence, against 7.7% in arm A), because the poisoned files stay while most benign project/ files are removed. Recall and false-retire rates are therefore not comparable to A without a baseline: the memory-dir heuristic and a retire-everything baseline are computed on cases_D below and reported next to the models. Prediction 2 is dropped as ill-defined under the changed prevalence; prediction 1 is kept but read together with these baselines. Results will be described as confounded (evidence removal plus prevalence shift).
