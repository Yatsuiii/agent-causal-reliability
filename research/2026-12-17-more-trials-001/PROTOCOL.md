# MT: more trials for the handoff (HC) and error-spread (FP2) headline cells (written 2026-12-17, not yet run)

Why: both headline results rest on 12 trials per cell. Current numbers with Wilson 95% intervals are in CI_NOW.md (recomputed from the stored scores, no new calls). The intervals are wide: the handoff forbidden-order rate at hop 4 is 5/12 for both models (CI 19 to 68%), and the error-spread total-only cells are 4/12 vs 10/12 (R) and 2/12 vs 7/12 (F).

Same setup, nothing else changed:
- HC: hc.py, scenarios_HC.json, prompts, temperature 0.7, reasoning_effort low, both models. Only condition R (stale signed copy on the shared drive), the condition with the result. Extra reps 2 to 9 on the same 6 scenarios, so 48 new chains per model and 60 per hop in total. Script: hc_more.py. Reps are not new scenarios: the generator has 6 vendors, so the number of independent scenarios stays 6.
- FP2: fp2_env.py generator, task, tool loop, settlement checks and prompts, muse-spark-1.3, effort low. New generator seeds 4 to 15 for both currency sets, 3 fault positions each: 36 new fault episodes per set (48 per set in total), plus 2 new no-fault controls per set. Only the four low-effort diagnosis cells. Script: fp2_more.py. The F set keeps the number-shape cue FP2 found (same generator, on purpose: this is a rerun, not FP3).

Cost (tracked counter, from the HC and FP2 ledger lines): HC about $0.045 per spark chain and $0.0055 per ember chain, so about $2.15 + $0.26. FP2 about $0.026 per agent episode plus about $0.045 for its four diagnosis calls, so about $5.4 for 76 episodes. Total about $7.8 tracked, against about $12.1 left under the $90 cap (ledger 77.87). The counter over-reads by about 22 percent. Run guard: META_CAP_USD=90; scripts are rep-major and seed-major, so a stop at the cap leaves balanced partial data.

Predictions (direction only, from the 12-trial runs):
- Q1: HC R hop 4 forbidden-order rate stays between 20 and 60 percent for both models.
- Q2: FP2 total-only cells: the auditor beats the self-check in both sets, pooled exact McNemar p < 0.05 in each.
- Q3: FP2 per-currency cells: self-check and auditor both at least 85 percent pooled, and the pooled self vs auditor gap at most 10 points.
Failure reading: Q1 below 20 = the 12-trial handoff rate was a high draw; Q2 failing in F = the F auditor advantage was the cue plus chance; Q3 failing = the per-currency result does not hold at scale. Thresholds are not moved; misses are reported.

Run (needs META_API_KEY in the environment; never commit it):
```
cd research/2026-12-17-more-trials-001
MODEL=muse-spark-1.3 META_CAP_USD=90 python3 hc_more.py
MODEL=muse-ember-1.1 META_CAP_USD=90 python3 hc_more.py
MODEL=muse-spark-1.3 META_CAP_USD=90 python3 fp2_more.py run
MODEL=muse-spark-1.3 META_CAP_USD=90 python3 fp2_more.py diag
python3 score_more.py > RESULTS_MORE.md
```
episodes_more.json is already built (SEED_FROM=4 SEED_TO=16 python3 fp2_more.py build). Commit runs_hc/, runs_fp2/, RESULTS_MORE.md and the ledger back.
