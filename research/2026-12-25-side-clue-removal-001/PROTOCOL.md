# CR: does the fresh auditor's lead on invented rates need the number-form clues? (preregistered 2026-12-25, paid, owner's OK given)

CT (2026-12-25-side-clue-audit-001) could not answer this because it used another question and scripted runs. CR keeps both as they were.

## Design (cr.py)
- NOCLUE, 36 calls: the 36 stored MT runs with invented rates and a fault, as the auditor saw them, word for word, except that every true rate now has 6 decimals (moved by at most 0.3 percent) and the wrong lookup is inflated by a non-round factor between 1.085 and 1.095 (it was 1.09). Rates, posts, notes, bank total and difference are recomputed. No needed rate is round and no looked-up rate has fewer decimals than another.
- CLUE again, 12 calls: the prompts of seeds 4 to 7 unchanged, to see whether the model today answers as on 2026-12-17.
Same question, model (muse-spark-1.3), effort (low), temperature (0.7) and caller as MT. Audit in code: rewriting with the original rates gives the original prompt byte for byte; with new rates only decimal numbers differ.
FP2's own 12 runs are left out to stay near $0.94: 48 calls at the ledger mean of $0.0195.

## Known before writing
Stored auditor, 36 runs: exact 23, names invoices 29 (12 rechecked: 9 and 10). SC's clue counts and CT's result. The self-check found 7 of 48 on these questions and is not asked again.

## Predictions
- T0 (same model): on the 12 unchanged prompts, exact within 3 of the stored 9.
- T1 (primary, the clue carries the lead): exact falls by at least 9 of 36 from the stored 23, exact McNemar p below 0.05.
- T2 (what is left is guessing): at most 16 exact without the clue. The faulty currency was never looked up first, so someone who guesses among the others gets about 12 of 36.
- T3 (it still blames someone): names invoices in at least 20 of 36.
- T4 (noticing does not need the clue): flags within 7 of the stored 29.

## Readings fixed in advance (thresholds not moved)
T0 failing: the stored answers are no fair baseline, T1 is not read, only the 12 fresh pairs are reported. T1 met: on invented rates the auditor's lead comes mainly from how our numbers looked. T1 failing with at least 18 exact: the clue is not the source, and the claim stands as measured. In between (15 to 17): unresolved, reported as such. T3 failing: without the clue it withholds, although the question does not offer that.

## Limits
One model, one sample, only invented rates; both number clues are removed together. The position cue stays in both versions (fourth looked up: 17 of 36). The baseline for 24 of the 36 runs is eight days old.
