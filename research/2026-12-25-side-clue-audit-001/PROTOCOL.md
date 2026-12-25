# SC: which blind rules find the faulty currency, and an FP3 item set where none does (preregistered 2026-12-25, offline, $0)

This is analysis of stored runs plus building items. No model is called. Several experiments already ran on 2026-12-25 IST, so the day has no further experiment slot.

## Question
With one total the log cannot show which currency's rate is wrong, yet on FP2 and MT (Spark, 96 fault runs) a fresh auditor names the exact wrong set in 70 and the self-check in 27. The paper says the auditor "probably wins through side clues". SC asks which clues are in the items: how often does a rule that needs no knowledge of the true rate point at the faulty currency, and does the auditor win where such a rule works? FP3's items have a known flaw (the faulty currency is never looked up first), so SC also builds a set where every listed rule is at chance.

## Rules (sideclue.py). Each picks one of the four currencies; ties share the credit
Position: FIRST, SECOND, THIRD, FOURTH looked up. Size: MOST (largest posted USD), BIGINV (holds the largest single posted invoice), COUNT (most invoices), SMALL (needs the smallest relative rate change to explain the difference). LASTINV (currency of the last invoice). Number form: CLEAN (the rate it would need is within 3e-6 of a number with at most 4 decimals), FORMAT (its looked-up rate has the most decimals). Chance is 25 percent when all four currencies are looked up.
Sets: FP2 and MT fault runs, stored lookups (R real rates 48, F fictional rates 48); FP3 numeric fault items (12); FP5 items (12); new set FP3B (16).

## Disclosure
Known before writing: FP2's post hoc cue analysis on 24 of the 96 runs (fp2_cue_analysis.py: clean needed rates and the decimals cue exist), the FP3 and FP5 position flaw, and all auditor and self scores. MT's 72 runs have not been checked for these cues.

## Predictions
- S1 (number form gives it away): in F, 48 runs, CLEAN credit at least 75 percent and FORMAT credit at least 75 percent.
- S2 (position and size do not): in R and in F, no position or size rule and not LASTINV reaches 50 percent.
- S3 (the auditor uses the form in F): of the auditor's exact answers in F on the total-only check, at least 80 percent state the true rate, which is not in the log.
- S4 (the old local items work against position and size guesses): in FP3 and FP5 pooled (24), FIRST, BIGINV and SMALL each get at most 10 percent.
- S5 (the new set is neutral): in FP3B every rule gets 25 percent, except CLEAN and FORMAT, which must single out no currency.
S5 is a build requirement, checked in code; it is listed so that a failure is reported.

Failure readings: S1 failing means that the clean number is not a general cue and the auditor's lead in F is unexplained. S2 failing means that part of the FP2 and MT hit rates can be a guess by place or size. S3 failing means that the auditor finds the culprit in F some other way. S4 failing means that the flaw is limited to position.

## Limits
A rule that works shows that a clue is available, not that the model used it; S3 is the only look at use, and it is a string match. Association only: the test that removes the clue is FP3B, which is not run here.
