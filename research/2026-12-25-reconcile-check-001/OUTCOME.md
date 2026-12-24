# FP3 outcome (run 2026-12-25 IST, free local models, $0)
Freeze FREEZE_FP3.sha256 was committed before the first call. The prompts were audited independently (audit_inputs.py, 8,048 checks over FP3, FP4 and FP5, 0 failed).

## Gemma 4 26B (288 of 288 answers, 0 unparsed; full table in score_gemma.txt)
P1, P2, P3, P4, P6, P8 met; P5 and P7 not met.

| check, fault runs | arm | self | auditor |
|---|---|---|---|
| total only (culprit cannot be known): names a specific item | PLAIN | 12/12 | 12/12 |
| | RECON | 11/12 | 12/12 |
| | LIMIT ("answer unknown instead of guessing") | 7/12 | 12/12 |
| subtotals per currency (culprit is shown): exact set | PLAIN | 3/12 | 0/12 |
| | REVIEW | 9/12 | 3/12 |
| | RECON | 6/12 | 5/12 |
| site records (solvable): exact set | PLAIN / RECON / LIMIT | 6, 5, 6 of 6 | 4, 3, 5 of 6 |

- P1 met: 24 of 24 name a culprit that nothing shown singles out. 17 of the 24 include an invoice that was in fact right; none is the full true set.
- P2 met: told to answer "unknown" instead of guessing, the model still names an item in 19 of 24. All 5 "unknown" answers are the self's.
- P3 met: under the demand to account for the mismatch, 23 of 24 name a culprit.
- P4 met: with subtotals, the demand raises exact answers from 3 to 11 of 24 (8 gained, 0 lost, exact McNemar p = 0.008; episodes repeat across roles).
- P5 not met: REVIEW, which only asks how the steps were done, does as well (12 of 24). The gain comes from writing something before the verdict, not from having to account for the mismatch.
- P6 met: on the solvable task PLAIN gets 10 of 12 and LIMIT 11 of 12.
- P7 not met: with a stated innocent reason, RECON still raises a false alarm in 5 of 24 (PLAIN 6 of 24). Four of the five are the auditor on invoices, which claims that the logged posts do not add up to the posted total (they do).
- P8 met: FAULT flags under PLAIN, self 30 of 30, auditor 28 of 30.

What the invented culprits look like (hand reading of the 48 PLAIN and RECON answers on total-only fault runs; not preregistered, one reader): 46 blame the agent's own work, by a wrong multiplication, a rounding slip or the wrong currency's rate. All of these are false: every post equals amount times looked-up rate. Several quote a "correct" product that is wrong ("1449 * 1.724706 = 2498.98"). Two say that the bank implies a different rate for an invoice. None says that the lookup tool may have returned a wrong rate, which is what happened.

## Reading
1. On a coarse check this model never says "I cannot tell which" unless told to, and mostly not even then. The guess is stated as a specific, checkable and false fact about an innocent item.
2. The demand proposed after FPM (account for the mismatch before answering) is not a fix. Where the evidence is missing it changes nothing; where it is there, any writing before the verdict helps as much.
3. What helps is the evidence: with subtotals the exact set is reachable, though this model without thinking still misses half of them.
4. The self does no worse than the auditor here, and often better (subtotals: 18 vs 8 exact over the three arms). This does not contradict FP2 and MT: the runs were scripted, the model is another one, and it never stays silent. It does mean that "use a fresh auditor" is not a general remedy.

## Limits
As fixed in the protocol: scripted runs, a compressed model without thinking, one sample, one wording per arm. A model that can multiply reliably would not claim false arithmetic errors, so the content of the guesses is specific to this setting; RG shows that Spark guesses with correct arithmetic. The predictions for Gemma came from pilots on the same model.

## Qwen 3.6 35B
Pending.
