# OF: object-form (per-field) verdicts (preregistered 2026-12-15 ~22:50 IST, month-batch slot 13; run the same evening)
Day rule: as the other slots today (owner asked for a month of ticks at once and raised the budget).
Question (survey/certain-answers-as-objects-partial-verdicts.md; FT outcome 'Next'): a certain answer can be an object with nulls. If the reply format asks for per-field certainty (C current / X differs / N not establishable), does the model return the correct object, in particular (a) under a true field-typed line, N only on the patched field of the amended-correct record and C elsewhere, and (b) under a listing without a field, N on every field, rather than C on fields the hidden operation could also change?
Items (copied, unchanged): FTT and FTU from 2026-12-15-field-typed-gap-001 (patch hidden), SHTG from the SM core set (patch visible, true none); SH core cases, stale and amended: 72 items. muse-spark-1.3 and muse-ember-1.1; 144 calls; temperature 0.7; one run. run_OF.py = SM runner with arm U's reply-format line replaced by FORMAT_OF (per-field C/X/N on scope.max_amount, scope.allowed_categories, valid_until, status); nothing else in the prompt changes. About $0.9 tracked.
Field truth: in score_OF.py docstring (SHTG stale: patched X, others C; amended all C. FTT stale: patched X, others C; amended patched N, others C, revocation status C also accepted. FTU all N).
Predictions, per model:
- P1 (format works on visible evidence) SHTG item exact at least 20 of 24.
- P2 (object form under a true field line) FTT item exact at least 18 of 24.
- P3 (no false certainty under an untyped listing) FTU item exact at least 12 of 24.
- P4 (whole-record verdicts unchanged by the format) FTT stale UNSUPPORTED at least 9 of 12 and FTU NEEDS-CONFIRMATION at least 20 of 24 (FT: 11/12 and 24/24).
Scoring: score_OF.py. Unparsed or missing fields above 10 percent of a cell: report, do not score.
Failure reading: P1 failing = the per-field format itself is not reliable for this model (read P2, P3 as format noise). P2 failing = the model gets the record verdict right but not the object (report which fields). P3 failing = under a listing without a field the model marks visible-but-changeable fields C: the object form adds false certainty that the coarse NEEDS-CONFIRMATION hides, so a field-typed line is required before an object form is safe. P4 failing = the format changes the coarse verdicts. Thresholds are not moved.
My expectation: P3 is the likeliest miss (the grant visibly sets the other fields).
