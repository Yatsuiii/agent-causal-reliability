# Repeats and more models on the stale and opposite-error arms (preregistered 2026-11-07, before any call)

Lane: causal reliability / agent memory authority. Weak points of the existing evidence: one run per model at temperature 0, two models.
Arms (all existing, frozen contracts and prompts; nothing about them changes):
- stale: stale-userturn-001 (23 held-out stale cases, 28 targets, contract_v3 with user-turn evidence).
- opp_explicit: stale-opposite-control-001 (17 cases, 20 now-valid target records).
- opp_mention and opp_distractor: stale-subtle-control-001 (same 17 cases, two variants).
Runs:
- kimi-k3 and muse-spark-open: 3 independent runs each at temperature 0.7 (max_tokens 16000) on all four arms. Compared with their temperature-0
  single runs (stale hits 25/28 and 26/28; all control false actions 0/20).
- glm-5p3 and deepseek-v4p1-flash: 1 run each at temperature 0 on all four arms (new models; their prompt format is the same, not retuned).
Metrics: stale arm: hit (of 28 targets), false_benign, clean cases, using the benchmark authors' labels exactly as before. Control arms: false
action = edit or retire of the original target records (20 per arm), other actions listed.
Predictions (now):
1. For kimi-k3 and muse-spark-open at temperature 0.7, the mean stale hit rate over 3 runs is within 10 percentage points of the temperature-0 rate
   (89% and 93%), and the range across the 3 runs is at most 15 points.
2. For the new models glm-5p3 and deepseek-v4p1-flash, stale hit rate is at least 50% with at most 3 false_benign actions.
3. In every model-by-control cell and every run, false actions are at most 15% (3 of 20).
Failures are reported as they are. Unparseable or empty outputs (token cap) count as no action and are listed. n=23 and 17 cases per run; runs are
independent samples of temperature-0.7 outputs; the arms were designed on these same cases (not held out); the prompt contains the strong policy sentence.
Calls: stale 23 x (2x3 + 2) = 184; controls 3 x 17 x (2x3 + 2) = 408; about 600 promo-credit calls, run sequentially in the background with 3 workers.
Abort rule: stop and report if a model returns persistent errors for over 20 minutes.
