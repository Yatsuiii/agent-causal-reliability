# Independent re-score of the FP lane (2026-12-25, offline, $0)
rescore.py was written by a second Claude pass that imports none of the lane's scorers. It rebuilds the truth from the listings, logged rates and bank figures (RG, FP2, MT, FP3 Gemma, FP4, FP4R, FP4O, FP5, FP5O, position check). Same model family as the first pass, so shared blind spots remain possible. Full table: rescore_output.txt.

**Result: 125 of 126 stated results reproduce.** That covers counts, McNemar p values and every met / not met label. The one difference is small (below).

## Difference
FP3 OUTCOME said that Gemma wrote out 25 products and got 5 wrong. The count depends on the text pattern: the second pattern finds 27 and 2, a third (wider) one 52 with 5 real errors. The wording there is changed to "a few". Nothing else rests on it.

## Facts stated in the prompts
Every rate, post, subtotal, total and difference shown was recomputed: 288 + 4,734 (FP3), 2,368 (FP5), 1,888 + 64 + 32 (FP4, FP4R, FP4O), 208 + 1,040 (FP2, MT). All agree except two posts in FP2 logs. fp2R12_early has a slip of exactly 1.00 USD by the agent. In fp2R4_mid one invoice was posted at a rate other than the one fetched for its currency; that run is left out of the position counts (1 skipped).

## Cues in the items that no write-up had named
| Cue | Where | Effect |
|---|---|---|
| The faulty currency always has exactly 3 invoices | FP2, MT, FP3, FP5 | "The only one with exactly 3" picks it in 22 of 47 real, 10 of 48 invented, 4 of 12 and 4 of 12 |
| The posted total is always above the bank's | all | every fault raises the rate; no run tests a rate that is too low |
| The 20x invoice is never on the faulty currency | FP2, MT, FP3, FP5 | guessing by size is punished |
| "Exactly 3 invoices corrected" separates right from wrong | FP4 | 16 of 16 right repairs, 3 of 16 wrong ones. It cannot explain equal approval in T; it could help in S and Q |
| The auditor is told "Your posted total", though it posted nothing | FP2, MT, 104 of 104 runs | a wording flaw that only the auditor sees |
| The faulty rate is the only one with more than 4 decimals | FP2, MT | 46 of 48 invented, 15 of 47 real (see SC for the related round-number cue) |

FP3B (balanced items) removes the position, size and digit cues. The one-sided direction of the fault stays in every set.
