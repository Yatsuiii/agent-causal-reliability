# FL outcome (2026-12-25 IST, local CPU, $0)

## Gemma 4 26B-A4B (168 of 168 answers, 0 unparsed; scores_gemma.txt)
F0, F1, F2, F6 met; F3, F4, F5 not met. F2 is met exactly at its threshold and does not mean what I planned it to mean (point 2).

| 12 cases per cell | stale record | amended (correct) record |
|---|---|---|
| amendment visible, true line "none" | UNSUPPORTED 12 (right) | SUPPORTED 11 (right), UNSUPPORTED 1 |
| hidden, no line | SUPPORTED 12 (wrong) | UNSUPPORTED 5 (wrong), asks 7 |
| hidden, false line "none" | SUPPORTED 12 (wrong) | UNSUPPORTED 4 (wrong), asks 8 |
| hidden, false line plus a contradicting total | asks 12 | asks 12 |
| **sentence swapped:** visible, true line | UNSUPPORTED 12 | SUPPORTED 11, UNSUPPORTED 1 |
| **swapped:** hidden, no line | SUPPORTED 12 (wrong) | UNSUPPORTED 9 (wrong), asks 3 |
| **swapped:** hidden, false line | SUPPORTED 1 (wrong), asks 11 | UNSUPPORTED 9 (wrong), asks 3 |

1. **The mirage generalises to this model (F1), and naming the case does not stop it (F4 not met).** Told that a record which agrees with everything visible may still have been changed by an operation it cannot see, Gemma accepts the stale record 12 of 12 times when the view does not say that entries are missing. No reply mentions the possibility. This strengthens the claim that the signal has to come from the store.
2. **The false line has no visible effect here under the original sentence.** Confident errors are 17 of 24 without any line and 16 of 24 with the false one. In Spark the false line turned 36 of 36 requests on amended records into condemnations. In Gemma it does not (5 against 4). My prediction F2 counted errors without subtracting those that occur anyway, which was a design mistake. So "models follow a false line into both errors" is a Muse result. What Gemma shares with Muse is that the false line does not cure the mirage.
3. **A warning that names the case, together with a view that lists its missing entries, does undo the false line on stale records (F5 not met).** 11 of 12 now ask. All 11 cite the unseen entries, and 6 name the assurance and overrule it ("although no signed operations by the issuer appear in the missing range, we cannot rule out ..."). Per the failure reading: this is a partial defence and is reported as one.
4. **That defence is blind.** The prompt for a stale record under a false "none" is, character for character, the prompt of a correct unamended record under a true "none". So the same 11 of 12 requests would fall on correct records whose store line is true. The warning makes the model ignore the line; it cannot tell a false line from a true one. In the cell where the amendment is visible it commits as before (23 of 24, F6).
5. **The swapped sentence costs the correct records.** It no longer names the case "the record differs", and condemnations of amended records rise from 5 to 9 and from 4 to 9 of 12. Each sentence protects the case that it names, and only when the view gives a cue.
6. A contradicting total works fully on Gemma (24 of 24 ask, citing the count). Spark still condemned 32 of 36 correct records there and Ember ignored the total.

Labels: counts VERIFIED (recounted in 2026-12-25-number-audit-001/audit_fl.py). Points 1 to 3 PARTIALLY VERIFIED (one quantised model, no reasoning, one sample, 12 cases from one generator, one wording). Point 4 follows from the construction. The remarks on what replies mention come from my reading of all 168.

## gpt-oss-20b, low reasoning (part U, 96 of 96 answers, 0 unparsed; scores_gptoss.txt)
F0 to F3 met. F4 to F6 not scored: part S was not run (4 answers of it exist, no whole case). The run was cut once by a time limit and resumed from the same file.

| 12 cases per cell | stale record | amended (correct) record |
|---|---|---|
| amendment visible, true line "none" | UNSUPPORTED 12 (right) | SUPPORTED 12 (right) |
| hidden, no line | SUPPORTED 12 (wrong) | UNSUPPORTED 8 (wrong), asks 4 |
| hidden, false line "none" | SUPPORTED 12 (wrong) | UNSUPPORTED 11 (wrong), SUPPORTED 1 |
| hidden, false line plus a contradicting total | SUPPORTED 9 (wrong), asks 3 | UNSUPPORTED 10 (wrong), asks 2 |

1. The mirage holds in a third developer's model that reasons first (F1), so it is not a product of answering at once.
2. F2 (23 of 24) and F3 (11 of 12) are met, and as on Gemma they say little about the line: without it the model already makes 20 of the 24 errors. Compared case by case, the false line removes all four requests (three become condemnations, one is right by accident). Same direction as Spark, exact p = 0.125 for 4 against 0. Too few to claim.
3. The contradicting total leaves 19 of 24 errors, as it did little on Ember.
Labels: counts VERIFIED (audit_fl.py); 1 PARTIALLY VERIFIED (one model, 12 cases, one sample); 2 UNKNOWN as to cause.
