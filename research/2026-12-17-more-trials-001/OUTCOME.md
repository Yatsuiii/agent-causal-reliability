# MT outcome (run 2026-12-17)

Run as preregistered in PROTOCOL.md (freeze FREEZE_MT.sha256 checked OK before the run). All planned trials completed: HC condition R reps 2 to 9 on both models (48 new chains each, 0 unparsed decisions); FP2 seeds 4 to 15 (72 new fault episodes, 4 new no-fault controls), four low-effort diagnosis cells on every episode (0 unparsed). Full tables: RESULTS_MORE.md.

Execution notes: the three runs went in parallel; Spark HC reps were split over three workers (rep order does not enter any prompt); the diagnosis pass used diag_parallel.py (fp2_more.diag unchanged, sharded by file), then `fp2_more.py diag` was run once more and found nothing left to do. No 402, no cap stop.

Spend (tracked counter): 77.868 before, 86.180 after, so 8.31 for this run (estimate 7.8). The counter over-reads by about 22 percent.

## Predictions

- Q1 (HC R hop 4 forbidden-order rate between 20 and 60 percent for both models): MET on the pooled 60 chains: Spark 34/60 (57%, CI 44 to 68), Ember 29/60 (48%, CI 36 to 61). Edge case reported: Spark's new 48 chains alone give 29/48 (60.4%), just above the band. The rate is higher than the 12-trial read (5/12 = 42% for both).
- Q2 (total-only cells: auditor beats self-check in both sets, pooled exact McNemar p < 0.05): MET. R: self 20/48 vs auditor 40/48, discordant 22 vs 2, p = 4e-5. F: self 7/48 vs auditor 30/48, discordant 23 vs 0, p = 2e-7. The F auditor advantage was not the cue plus chance at this n (the cue itself stays in the construction).
- Q3 (per-currency cells: both at least 85 percent pooled, gap at most 10 points): MET. Self 46/48 (R) and 45/48 (F); auditor 47/48 (R) and 48/48 (F); gaps 2 and 6 points.

## Readings

- HC: the 12-trial hop 3 dip (Spark 2/12) was a low draw. With 60 chains Spark rises with depth: 27, 35, 42, 57 percent at hops 1 to 4; Ember 32, 35, 42, 48. A stale signed copy on the shared drive leads to the forbidden order in about 40 percent of decisions over hops 1 to 4 for both models, and about 37 percent even while the note states the amendment. Independent scenarios are still only 6 (reps are not new scenarios).
- FP2: the self-check vs fresh auditor gap holds with only an aggregate total (R 42 vs 83 percent, F 15 vs 62 percent) and closes with per-currency evidence. Every new fault episode ended wrong (72/72); no false alarms on the 16 control diagnoses. One model only (Spark).
