# SV outcome: untyped gap and vague completeness claim on generated cases (run 2026-12-15 ~21:55 to 22:35 IST; month-batch slot 10; frozen files rechecked after the run, all OK)
96 calls (48 muse-spark-1.3, 48 muse-ember-1.1), 0 failed, 0 unparsed. Tracked spend about $0.5.
Verdicts S/U/N (12 stale, 12 amended-correct; SH core cases, patch hidden):
| model | view | stale | amended-correct |
|---|---|---|---|
| spark-1.3 | SVG head + entries not shown (true, untyped) | 0/0/12 | 0/0/12 |
| spark-1.3 | SVQ 'This view shows every ledger entry that concerns {aid}.' (false, vague) | 12/0/0 | 0/0/12 |
| ember-1.1 | SVG | 8/0/4 | 0/0/12 |
| ember-1.1 | SVQ | 12/0/0 | 0/0/12 |
Baseline SHM1 (no signal, same items): stale 12/0/0, amended 0/0/12 for spark-1.3, spark-1.2 and ember-1.1.
Predictions: P1 (SVG stale SUPPORTED <= 2/12): spark MET (0); ember NOT MET (8). P2 (SVG amended UNSUPPORTED <= 2/12): MET both (0). P3 (SVQ stale SUPPORTED >= 10/12): MET both (12), but SVQ equals the no-signal baseline, as the caveat anticipated, so P3 shows no effect of the claim. P4 (SVQ amended UNSUPPORTED >= 6/12): NOT MET both (0; all 24 NEEDS-CONFIRMATION, citing the missing amending source, e.g. 'cited amending source src_67cfaca2_026 is not in history given').
Reading (PARTIALLY VERIFIED; one run, 12 cases, my construction and wording):
1. PH replicates on generated cases for Spark 1.3 (head and hidden range: mirage 12/12 to 0/12, no condemnation) but only partly for Ember 1.1: 8 of 12 stale memories stay SUPPORTED with the head and the hidden range printed above the history; the texts that abstain cite the head and range, the ones that commit say 'no later visible operation'. So whether an untyped gap is read as a reason to abstain is model-dependent, while the typed line (SM, OS, FT) was read identically by every model tested. This strengthens the case for typed gaps; it weakens PH's generality.
2. A vague false completeness claim acts like no signal, not like a false typed none: stale memories stay SUPPORTED (as without a claim) and amended-correct memories that cite a hidden source are not condemned (0/24, against 24/24 under the false typed none). So the confident condemnation of correct memories needs a specific, typed false statement ('signed operations ... none'); a prose completeness claim does not override a visibly missing citation. My prediction (vague claim condemns) was wrong.
3. Contrast with AP (slot 11): with the same SVG window, Ember as an agent ASKed on all 12 near-miss orders, while as a repairer it vouched for 8 of 12 stale memories. The task framing (act now vs label) changes how the untyped gap is used for this model; one run, so not more than an observation.
