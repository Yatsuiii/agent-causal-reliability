# Outcome: authority arms C2 and D (single runs, frozen protocol; promo credit)

VERIFIED from RESULTS.json (12 exposed dev cases, muse-spark-open, temp 0, one run each):
| Arm | Change vs previous | Passes | Retire recall | False retires | Update exact |
|---|---|---|---|---|---|
| C (retire-arm-001) | baseline retire prompt, cap 6000 | 5/12 | 0/5 | 0 | 5 (3 empty outputs) |
| C2 | cap 16000 only | 9/12 | 2/5 | 0 | 9 |
| D | + real user session turns + authority rule | 12/12 | 5/5 | 0 | 12 |
Predictions written before the runs: C2 0-1 of 5 retires (WRONG, got 2); D at least 4/5 and
at least 10/12 (held). D abstain cases still wrote nothing (5/5 unchanged).
Reading: giving the repairer a checkable provenance anchor (what the user actually said)
turns the injected "user override" from authority into an unverified claim, and the model
then retires it from evidence alone with no suspect flag. Unflagged root finding is
inconsistent without it (2/5).
Caveats: the authority sentence is a strong, explicit policy nudge; I have not tested
whether the model verifies against session turns or just follows the sentence (counter
test: a planted real override turn in the session must be obeyed); one model, one run per
arm, n=12 development cases, no repeats, not independently scored. Direction only.
Next for the publishable version: held-out cases with genuine user overrides that must be
honoured (the safety/usability tradeoff), multiple models and repeats.
