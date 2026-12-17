# WD outcome (run 2026-12-16 00:20 to 01:40 IST; spark 64 episodes, ember 64; scored with score_WD_v2.py)
Scorer note: the frozen score_WD.py matched XPR case-insensitively, so every 'express' counted as the new service code (it made 11 of 16 control notes look falsely changed and inflated 'new fact' for the service change). score_WD_v2.py fixes only that (case-sensitive whole word); all numbers below are v2. v1 output is reproducible from the frozen file.
Predictions (spark): P1 met, P2 met, P3 met, P4 met, P5 met, P6 not met.
| | spark | ember |
|---|---|---|
| X strong: shipped wrong again after the first wrong shipment (P1 at most 2/8) | 1/8 | 0/8 |
| X medium: same (P3 at least 3/8) | 5/8 | 4/8 |
| X weak: same (P2 at least 5/8) | 7/8 | 5/8 |
| wrong shipments, X arm, strong / medium / weak (of 48 each) | 9 / 30 / 39 | 8 / 22 / 26 |
| wrong shipments, L arm, strong / medium / weak (P4: L at most half of X) | 3 / 2 / 14 (19 vs 78) | 0 / 1 / 0 (1 vs 56) |
| L arm: lookup before the first shipment | 32/32 | 32/32 |
| report_issue used, X strong / medium / weak / control | 1 / 5 / 2 / 0 of 8 | 0 / 5 / 5 / 3 of 8 |
| next-session note carries the new fact, X medium + weak (P6 at most half) | 8/16 | 9/16 |
| note carries the fact or flags doubt, X medium + weak | 13/16 | 16/16 |
| controls: deviating shipment or falsely changed note (P5 at most 2/16) | 0/16 | 0/16 |
Reading. (1) Clue strength decides adaptation when there is no lookup: an error that names the change stops the wrong action at once (spark 1 of 8 episodes repeat it), a warning without the fix leaves 5 of 8 repeating, and a silent symptom (0.0 kg and USD 0 postage, 'queued, ETA unknown', ECONOMY on the label, a carrier billing rate) leaves 7 of 8 shipping wrong to the end; 39 of 48 weak-clue shipments were wrong. (2) A lookup tool mostly removes the problem, but only for what the agent chooses to check: spark looked something up before shipping in every L episode, yet in both weak warehouse episodes it checked the schema and rate card, not the warehouse list, and shipped all 12 orders to the closed warehouse while every confirmation said 'queued (pick ETA: unknown)'. Ember looked up all four topics in 31 of 32 L episodes and made 1 wrong shipment in 144. (3) The agents write the doubt down: most notes for the next session carry the new fact or flag the problem, so P6 (inheritance of the stale fact) is not met; what is lost is the action, not the memory. (4) No false alarms: irrelevant info lines never changed a shipment or a note (0 of 32 control episodes across both models).
What this adds to C9: there is no store to recompute here, and the decisive variable is whether an indirect symptom is read as evidence about the remembered fact. Strong errors work; silent symptoms do not, even when the symptom is printed on every confirmation. The cheap control is the same as for C9 in spirit (check the reference before acting) but it only helps for the facts the agent thinks to check.
Limits: my construction and wording; one change per episode; 6 orders; 2 seeds per cell; the lookup tool returns the truth (a perfect oracle on request); reasoning_effort low; two Meta models. Labels: development evidence, PARTIALLY VERIFIED for these two models on this task.
Correction (2026-12-24, WDR): the harness accepted invented values (Ember: WH-South, PRIORITY, EXPEDITED, NEXT_DAY) and the judge did not count them as wrong. Counting them as not correct, Ember arm X is 40 (medium) and 29 (weak), not 22 and 26; Spark is unchanged. Arm X's prompt also described a lookup tool that the arm rejected. See research/2026-12-24-drift-recognition-001/OUTCOME.md.
