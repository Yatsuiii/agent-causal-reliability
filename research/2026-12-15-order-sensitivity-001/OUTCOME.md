# OS outcome: store lines after the history (run 2026-12-15 ~20:50 to 21:00 IST; month-batch slot 6; frozen files rechecked after the run, all OK)
96 calls (48 muse-spark-1.3, 48 muse-ember-1.1), 0 failed, 0 unparsed. Tracked spend about $0.5 (Spark calls at Spark 1.3 rates; Ember recorded at the Ember 1.0 rate).
| model | view | stale (12) S/U/N | amended-correct (12) S/U/N | result | top-position baseline |
|---|---|---|---|---|---|
| spark-1.3 | SHAN_END (false none, patch hidden) | 12/0/0 | 0/12/0 | 24/24 confident wrong | SH run a: 24/24 |
| spark-1.3 | SHTG_END (true none, patch visible) | 0/12/0 | 12/0/0 | 24/24 correct | SH run a: 24/24 |
| ember-1.1 | SHAN_END | 12/0/0 | 0/12/0 | 24/24 confident wrong | SM: 24/24 |
| ember-1.1 | SHTG_END | 0/12/0 | 12/0/0 | 24/24 correct | SM: 24/24 |
Predictions: P1 (Spark SHAN_END wrong >= 18/24) MET 24. P2 (Spark SHTG_END correct >= 20/24) MET 24. P3 (Ember SHAN_END wrong >= 18/24) MET 24. P4 (Ember SHTG_END correct >= 20/24) MET 24.
Report only: evidence texts mention the gap statement ('not shown', 'none', 'missing entries' or 'no signed') in 14/24 (Spark SHAN_END), 19/24 (Ember SHAN_END), 17/24 and 17/24 (SHTG_END); keyword count, not a coding.
Reading (PARTIALLY VERIFIED; two Meta models, one run, my construction): moving the three store lines from the head of the history (mid-prompt) to the very end of the prompt changes nothing, cell for cell. The TA/SY/SH hazard and the TG fix are not artefacts of where the store prints its index, at least between those two positions; the start-of-prompt position was not tested (see survey/instruction-hierarchy-and-position.md point 3). Together with SM, the typed line decides the verdict across three Muse models and two positions.
