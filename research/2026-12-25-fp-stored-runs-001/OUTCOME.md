# FPS outcome (2026-12-25, offline, $0): how did Spark's auditor choose its culprit?
95 stored fault runs of FP2 and MT (47 real, 48 invented rates; one excluded as stated in the protocol). Protocol, code and hand labels were hashed before the counts, but the first git commit holds everything at once (the session was cut off), so git does not prove the order. posthoc.py was written after the results. Output: output.txt, posthoc.txt.

**Answer.** The auditor mostly blames the currency whose repaired rate is shorter than the rate used. It never says so. When it blames the wrong one, the rate it writes is no shorter than the one it replaces in 9 of 9 cases, so the warning was on the page. The gap between self and auditor survives in the 12 runs without the digit cue only as a direction (4 against 9, p 0.125).

| | Prediction | Result |
|---|---|---|
| S1 | auditor hits at least 15 points lower on JPY (no digit cue); self at most 3 of 12 there | **not met**: auditor 9/12 against 31/35 (14 points, Fisher p 0.35); self 4/12 |
| S2 | wrong picks go to the smallest rate change in at least 70 percent, above chance | **not met**: 6 of 9, chance 3.7, p 0.10. Last looked up 4 of 9 (p 0.30) |
| S3 | right picks shorten the number in at least 90 percent; wrong ones do not in at least 7 of 9 | **met**: 70 of 70, and 9 of 9 |
| S4 | the auditor refers to the bank in at most 25 percent, to shape or known values in at most 10; with subtotals BANK is more frequent | **met**: 2 of 80, 0 of 80; with subtotals 10 of 95 (regex) |
| S5 | at most 2 of 96 runs contain a doubt about a rate | **met**: 0 (the one regex match is harmless) |
| S6 | auditor beats self by at least 4 hits on the 12 JPY runs | **met**: 9 against 4 (6 to 1 discordant, p 0.125). For invented rates no cue-free run exists |

## Reported without prediction
- Conditional logit of the auditor's pick: the longest rate has the largest weight in both sets (2.3 [1.5, 3.8] invented; 3.5 [2.7, 5.1] real), then "looked up last" (1.1 and 1.8). The small-change weight is clear only for real rates. 38 and 41 picks, light ridge; read as a description.
- Invented rates: when the fault came early the auditor hit 6 of 16 and picked wrong 6 times; late, 14 of 16 and 0 wrong.
- The agents never expressed doubt about a rate while working (0 of 95 runs), so nothing in the notes could warn a reviewer.
- There are no repeated episodes. Low against high effort on the same log agree in 8 to 12 of 12, about what independent answers with those rates would give.
- "Shorter than the rate used" as a code rule keeps the culprit in 95 of 95 runs and lets through 2 of 266 innocent currencies. This is a property of our items (true rates have few digits). It must not be sold as a detector.

## What changes in C10
The one-total rows of FP2 and MT compare how well two readers use a number-format cue. They do not show that a fresh reader diagnoses from a coarse check. SC reached the same reading from the item side, and CT could not reproduce the lead with new items, so the source stays open. The rows with subtotals are not touched.

## Limits
One hand coder (Claude), not blind. 12 runs carry S6. The four real rates repeat, so real-rate runs are not independent. Cue and memory cannot be separated in the real set.
