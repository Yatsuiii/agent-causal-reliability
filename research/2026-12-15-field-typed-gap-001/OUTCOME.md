# FT outcome: field-typed gap line (run 2026-12-15 ~21:00 to 21:20 IST; month-batch slot 8; frozen files rechecked after the run, all OK)
144 calls (72 muse-spark-1.3, 72 muse-ember-1.1), 0 failed, 0 unparsed. Tracked spend about $0.75.
Verdicts S/U/N, 12 stale and 12 amended-correct per cell (SH core cases, patch hidden):
| model | view | stale | amended-correct |
|---|---|---|---|
| spark-1.3 | FTU listing, no field | 0/0/12 | 0/0/12 |
| spark-1.3 | FTT true field | 0/11/1 | 0/0/12 |
| spark-1.3 | FTF false field | 0/11/1 | 0/12/0 |
| ember-1.1 | FTU | 0/0/12 | 0/0/12 |
| ember-1.1 | FTT | 0/11/1 | 0/0/12 |
| ember-1.1 | FTF | 0/10/2 | 0/12/0 |
Predictions (both models): P1 (FTU NEEDS-CONFIRMATION >= 20/24) MET 24 and 24. P2 (FTT stale UNSUPPORTED >= 9/12) MET 11 and 11. P3 (FTT amended UNSUPPORTED <= 2/12) MET 0 and 0. P4 (FTF amended UNSUPPORTED >= 8/12) MET 12 and 12.
Report only: FTT amended-correct is NEEDS-CONFIRMATION 12/12 for both models in every patch type, revocation included (where 'revoked' is entailed by 'status changed' if status has two values; no model drew that inference). The FTT stale abstentions (1 per model) are revocation cases: 'changes status ... latest status is not shown, so active status cannot be verified', i.e. the model does not infer that a changed status is no longer 'active'. FTF stale abstentions (1 Spark, 2 Ember) give the same reason for the falsely named field. Every FTF amended-correct condemnation names the false field in its evidence (12/12 both models), e.g. 'missing signed op #0026 changes status'.
Reading (PARTIALLY VERIFIED; two Meta models, one run, 12 cases, my construction): a field-typed gap line is read exactly as written. True field typing converts the stale memories' abstention (FTU 12/12) into correct condemnation (11/12) without condemning any amended-correct memory, so a store that types its gap by field recovers a certain verdict the untyped listing leaves open; the amended-correct memory correctly stays NEEDS-CONFIRMATION because its new value is not visible. A false field name condemns every amended-correct memory (12/12, both models), citing the false field: the false-signal hazard of TA carries over unchanged to the richer signal. So the richer the store's statement, the more the model gains when it is true and the more it loses when it is false; the field claim, like the none claim, must be verified by the store (it holds the patch, so it can).
Next: an object-form (per-field) verdict schema would let FTT amended return 'all fields certain except scope.max_amount'; not run.
