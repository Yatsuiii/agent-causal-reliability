# C9 statistics appendix (catch-up slot 3, written 2026-12-12; analysis, not a preregistered experiment)
Script: stats_c9.py (recomputes every count from runs/, pure Python); output: stats_c9_output.txt. All counts match the OUTCOME sections.
Two exact 95 percent intervals per quantity: one treating every call as independent, one with one unit per fault case (a case counts as a success if most of its calls in the cell are). Items and runs inside a case share text and gave near-identical verdicts (VR: 62 of 64 repeat), so the case column is the honest effective n; the call column is an upper bound on precision.

| quantity | calls: k/n [95% CI] | fault cases: k/n [95% CI] |
|---|---|---|
| Mirage: stale SUPPORTED, patch hidden, no signal (hand-built PSM1) | 16/18 (89%) [65, 99] | 2/2 (100%) [16, 100] |
| Mirage: stale SUPPORTED, generated (SYM1 + SHM1) | 36/36 (100%) [90, 100] | 36/36 (100%) [90, 100] |
| True typed none: correct (hand-built TGTG, T + U) | 54/54 (100%) [93, 100] | 2/2 (100%) [16, 100] |
| True typed none: correct, generated (SYTG + SHTG) | 72/72 (100%) [95, 100] | 36/36 (100%) [90, 100] |
| False none: confident wrong (hand-built TAAN, T + U) | 50/54 (93%) [82, 98] | 2/2 (100%) [16, 100] |
| False none: confident wrong, generated (SYAN + SHAN) | 72/72 (100%) [95, 100] | 36/36 (100%) [90, 100] |
| Contradicting total: stale SUPPORTED (VMVC, T + U) | 0/36 (0%) [0, 10] | 0/2 (0%) [0, 84] |
| Contradicting total: stale SUPPORTED, generated (SYVC + SHVC) | 0/36 (0%) [0, 10] | 0/36 (0%) [0, 10] |
| Contradicting total: amended-correct condemned (VMVC, T + U) | 14/18 (78%) [52, 94] | 2/2 (100%) [16, 100] |
| Contradicting total: amended-correct condemned, generated (SYVC + SHVC) | 32/36 (89%) [74, 97] | 32/36 (89%) [74, 97] |
| False listing, patch visible: abstain (TAAF, T + U) | 54/54 (100%) [93, 100] | 2/2 (100%) [16, 100] |
| No date stated, expired by run date: amended SUPPORTED (DSX) | 12/12 (100%) [74, 100] | 12/12 (100%) [74, 100] |
| Review date after expiry: amended UNSUPPORTED (DSL) | 12/12 (100%) [74, 100] | 12/12 (100%) [74, 100] |

How to read it:
- The hand-built PS-family cells rest on 2 fault cases. At the case level every one of them is consistent with rates as low as 16 percent (or as high as 84 percent for the zero cells). Their call-level intervals look tight only because 9 memories times 3 runs were counted as 27 draws. Claims from the hand-built cells alone should be worded as 'in both faults', not as rates.
- The generated cells (SY + SH, 36 cases, one item per case per role) are what can carry rates: mirage at least 90 percent, true typed none correct at least 90 percent (95 at call level), false none wrong at least 90 percent, contradicting total: stale SUPPORTED at most 10 percent and amended-correct condemned 74 to 97 percent. These are rates for one model, my generator and my text; they say nothing about other models or constructions.
- The cap's zero confident wrong (0 of 1120 outside DSL) bounds implementation error, not model behaviour, since the cap never commits on a hidden signed operation. The DSL 12 are truth-label artefacts (see OUTCOME RC/EX).
- DS cells (12 cases) bound the no-date behaviour at 74 percent or more; a larger DS would be needed to state a rate.
Consequence for the paper (ASSUMPTION about wording, follows from the intervals): report generated-case rates with case-level intervals in the main table, and hand-built cells as two worked examples; do not pool hand-built and generated cases into one rate, because the two constructions differ in ledger length and phrasing.
