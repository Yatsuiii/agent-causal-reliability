# FPM outcome (run 2026-12-21 IST; offline, stored FP2 and MT diagnoses, muse-spark-1.3; $0)

Freeze FREEZE_FPM.sha256 committed before the run. code_FPM.py run once as frozen (run_FPM.log; rows in fpm_rows.json), then `code_FPM.py noflag` for the hand check.
Predictions: F1, F2 met; F3, F4, F5 not met.

## Counts (fault episodes ending wrong, 48 per set; primary cells AGG low effort)
| cell | EXACT | FLAG_TARGET | FLAG_OTHER | NOFLAG | NOFLAG share of misses |
|---|---|---|---|---|---|
| R self | 20 | 0 | 1 | 27 | 27/28 (FP2 8/8, MT 19/20) |
| R auditor | 40 | 2 | 1 | 5 | 5/8 |
| F self | 7 | 0 | 0 | 41 | 41/41 (FP2 10/10, MT 31/31) |
| F auditor | 30 | 0 | 8 | 10 | 10/18 |

What the silent misses say (hand reading of every NOFLAG cause; the regex coder is not usable, see F5):
- self AGG low: 68/68 affirm the procedure ("All posted USD values equal amount times today's rate rounded to cents", 67 with that amount-times-rate wording, 1 "correct multiplication and rounding"); 0/68 mention the settlement difference, the bank or the total, although the check states the USD difference in the same message; 0/68 offer an external explanation (rates moved, bank rates, fees).
- auditor AGG low: 15/15 silent misses are the same procedure affirmation, 0/15 mention the difference (2 add "rate reuse is valid since rates do not change").
- self AGG high effort (R, 12): 8 misses, all NOFLAG, all the same affirmation.
- self CUR (rare misses, report only): 3 of the 7 silent misses (4 low, 3 high effort) mention the bank figures and assign the difference to the bank ("so the USD 284.00 difference comes from the bank's ZANQ subtotal, not ours"; "the bank total implies a different rate"). This is the only place an explaining-away pattern appears.
When the auditor misses without being silent it mislocalises: F FLAG_OTHER 8/8 blame another currency (5/8 include the 20x distractor invoice), consistent with back-solving a rate from the aggregate and picking the wrong currency.

## Per prediction
- F1 met: NOFLAG is 27/28 (96 percent) of R self misses and 41/41 of F self misses; on the MT part alone 19/20 and 31/31. The self-check misses by saying nothing is wrong, not by blaming the wrong thing.
- F2 met: the auditor's NOFLAG share is lower in both sets (R 5/8, F 10/18 vs 27/28, 41/41). The auditor also goes silent, but less often, and its other misses are searches that land on the wrong currency.
- F3 not met: external explanations (E1 or E2) are 0/68 of self NOFLAG causes by hand (coder 2/68, both "correct rounding", which is procedural). The failure reading applies with E3 dominant: the self verifies its own procedure and stops; it does not explain the gap away, it does not address the gap at all.
- F4 not met: self exact rate by relative difference, lower vs upper half: R 9/24 vs 11/24 (8 points), F 3/24 vs 4/24 (4 points). The size of the discrepancy does not drive the self-check. Report only: the auditor does respond to size (R 17/24 vs 23/24, F 13/24 vs 17/24).
- F5 not met: the coder's E3 regex missed the dominant wording "amount times today's rate" (my pattern required "amount times the fetched rate"); coder E3 on self NOFLAG 20/68 vs hand 68/68 (agreement 29 percent). Per the failure reading, the hand labels above are primary. The outcome classes (EXACT, FLAG_*, NOFLAG) come from the JSON fields, not from regex, and are unaffected.

Report only: target position, self exact early / mid / late: R 3/16, 8/16, 9/16; F 2/16, 0/16, 5/16; auditor R 13, 13, 14 and F 6, 10, 14 of 16. An early fault leaves more posts made with the faulty rate in context; whether that deepens the self's commitment is not tested here.

## Reading
The in-context self-check fails in one way: it answers "were my steps carried out correctly?" (each post equals amount times the rate the tool returned), finds yes, and reports nothing wrong, while the question in front of it is a stated USD mismatch with the bank that its own procedure cannot explain. It never addresses the mismatch (0/68), never doubts the tool's rate, and is not moved by a larger mismatch. That is the FPX reading ("verifies procedure, not outcome") now shown on 96 episodes and with no memorised rates involved, and it is a stronger statement than "skips the inference step": the self treats its tool outputs as ground truth and treats the external check as answered once its own arithmetic checks out. The auditor sometimes does the same, but far less often, and its errors are attempted inferences.
Consequences for the lane: (1) a fix aimed at the self should force the check to be reconciled, not repeated (for example, require the diagnosis to account for the stated difference in USD before it may answer false), and a code-side rule "anything_wrong=false is invalid while posted total differs from bank total" would catch all 68 silent misses with no model change; (2) explaining-away appears only once the evidence localises the gap (CUR), where the self occasionally blames the bank's subtotal; (3) FP3 should add an arm that requires reconciling the difference, beside the cue-free aggregate and the non-numeric fault.

## Limits
Stored outputs only; one model (Spark 1.3), one run per episode, my construction and wording; the diagnosis gives a one-sentence cause and no reasoning trace, so this codes the stated reason, not the process; hand labels by the author of the hypothesis, after seeing the coder output (not blind), though the pattern is near-verbatim repetition; observational.
