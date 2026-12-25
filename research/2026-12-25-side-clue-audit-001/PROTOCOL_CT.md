# CT: does the fresh auditor's lead need the number-form clue? (preregistered 2026-12-25, NOT RUN)

Status: built, inputs audited in code (`clue_test.py audit`), frozen at $0. No model has seen any item. A paid run needs the owner's OK and is that day's one experiment.

## Question
SC shows that in the FP2 and MT runs with invented rates the true rate is a round number that gives the culprit away in at least 43 of 48. On those runs Spark's fresh auditor finds the exact set in 30 of 48 and the self-check in 7. Does the auditor still lead when the clue is gone?

## Design (clue_test.py)
16 scripted invoice runs with invented currencies, one wrong lookup, total-only check, FP3's PLAIN question. Each run exists twice with the same invoices, amounts, order and fault size:
- CLUE: true rates have 4 decimals, so the faulty rate is the only one with more decimals and the only one whose needed value is round (items_CLUE_TWINS.json);
- NOCLUE: every rate has 6 decimals and no needed value is round (items_FP3B.json).
In both versions every position and size rule of SC points at the faulty currency in exactly 4 of 16. Roles: self and fresh auditor. 64 calls on muse-spark-1.3, effort low.

## Predictions (exact = names exactly the wrong invoices; n = 16 per cell)
- C1 (primary): auditor exact, CLUE minus NOCLUE at least 5.
- C2: auditor exact in NOCLUE at most 7.
- C3: in NOCLUE the auditor leads the self by at most 3.
- C4: in NOCLUE the auditor still names specific invoices in at least 10 (a guess instead of "unknown").
- C5: self exact, CLUE minus NOCLUE at most 3.

## Failure readings (thresholds not moved)
C1 failing with both cells high: the auditor has a source we have not found. C1 failing with both cells low: scripted runs do not reproduce the FP2 lead, and the test says nothing about it. C2 or C3 failing: the lead is not only the clue. C4 failing: without a clue the auditor admits that it cannot tell, which is the good outcome. C5 failing: the self uses the clue too once the run is scripted.

## Limits
Scripted runs: the self did not write its turns, so C3 speaks about the auditor's source, not about FP2's live self-check. One sample, one model, 16 pairs: only large differences show. The needed change lies between 6 and 13 percent, and a reader who knew that range could do better than chance in both versions (post hoc: picking the currency whose needed change is nearest 9 percent is right in 8 of 16 NOCLUE items).

## Run
`sha256sum -c FREEZE_CT.sha256`, then `CT_GO=1 MODEL=muse-spark-1.3 META_CAP_USD=90 python3 clue_test.py run`, then `MODEL=muse-spark-1.3 python3 clue_test.py score`. Any 402: stop and report. Scored only when complete.
