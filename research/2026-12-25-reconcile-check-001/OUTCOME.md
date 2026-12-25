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

What the invented culprits look like (read after scoring; not preregistered, one reader). Checked in code: every post in the numeric episodes equals the listed amount times the rate that was looked up for its currency, to the cent. So any stated arithmetic slip, or use of another currency's rate, is false. In the 48 PLAIN and RECON answers on total-only fault runs:
- At least 14 say that another currency's rate was used for a named invoice.
- Some products are written out with a result, and a few of those results are wrong (2 to 5, depending on the text pattern used, corrected 2026-12-25; for example "1449 * 1.724706 = 2498.98"; it is 2499.10). Others quote the right product and still call the invoice miscalculated.
- 2 say that the bank implies a different rate or amount for an invoice, which is the closest to the truth. No answer says that the lookup tool may have returned a wrong rate, which is what happened.
- One answers "unknown", and some causes are too vague to be called false ("incorrect rate").

Which invoice gets blamed (posthoc_guess.py; not preregistered, four features tried): of 57 total-only answers over the three arms that name exactly one invoice, 19 name the one with the largest posted USD amount (5.7 expected if picked at random) and 12 name a truly wrong one (17.1 expected). The 57 answers come from only 12 episodes, so no test is given. The guess seems to follow size, not evidence. The low hit rate on the truth must not be read as worse than chance: see the item flaw below.

Item flaw, found while scoring FP5: in all 12 numeric fault items the faulty currency is never the first one looked up. A model that leans toward the first currency is then wrong by construction. Of 60 total-only answers that stay within one currency, 25 name the first one looked up (about 15 if picked evenly) and 13 the true one. So "exact 0" and the share of innocent items blamed in the total-only cells say little about how often such a guess would be right by luck. What stands is that a culprit is named when nothing shown supports one (P1 to P3 score the naming, not the hit). The subtotal cells are affected too, but equally in every arm.

## Reading
1. On a coarse check this model almost never says that it cannot tell which item is wrong (1 of 48 without the instruction, 5 of 24 with it). The guess is often stated as a specific, checkable and false fact.
2. The demand proposed after FPM (account for the mismatch before answering) is not a fix. Where the evidence is missing it changes nothing; where it is there, the plain review question helps as much.
3. What helps is the evidence: with subtotals the exact set is reachable, though this model without thinking still misses half of them.
4. The self does no worse than the auditor here, and often better (subtotals: 18 vs 8 exact over the three arms). This does not contradict FP2 and MT: the runs were scripted, the model is another one, and on the numeric fault runs it never stays silent. It does mean that "use a fresh auditor" is not a general remedy.

## Prior art
ClinDet-Bench (ACL 2026 Industry Track, read L1p-partial) already shows eight frontier models concluding when the evidence cannot decide (0.09 to 0.75 correct on undeterminable cases), with a cautious prompt helping only in part. P1 and P2 repeat that finding in another setting; they are not new. What is added: an agent's own log under a coarse and a fine check of the same run, self against auditor, the test of the reconcile demand, and what the guess blames.

## Limits
As fixed in the protocol: scripted runs, a compressed model without thinking, one sample, one wording per arm. A model that can multiply reliably would not claim false arithmetic errors, so the content of the guesses is specific to this setting; RG shows that Spark guesses with correct arithmetic. The predictions for Gemma came from pilots on the same model.

## Qwen 3.6 35B
Not run; the night's work was stopped before it. `MODEL=Qwen3.6-35B-A3B-IQ3XXS python3 fp3.py run` with the local server runs it (about 2 hours). Balance the position of the faulty currency first, or read only the flag and naming counts.

## Correction (same night)
The first pushed version said that 46 of the 48 causes blame the agent's own work and that all of these are false. That tally had not been made and does not hold; the paragraph above replaces it. The scored counts are unchanged.
