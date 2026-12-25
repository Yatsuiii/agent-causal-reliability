# FP7 outcome (run 2026-12-25, free local models, $0)
FREEZE_FP7.sha256 was committed before the first call.

## Qwen 3.6 35B (64 of 64 answers, 0 unparsed; score_qwen.txt)
G1 to G4 all met.

| two account subtotals, same length in both | right currency | another currency | "cannot tell" |
|---|---|---|---|
| SEP: the faulty currency has its own account | 29/32 | 3/32 | 0 |
| NOSEP: a right currency has its own account, three others still fit | 10/32 | 17/32 | 5/32 |

- **What helps is that the check separates the suspects, not that it shows more numbers.** With the same number of lines and figures, the culprit is found almost always in one arm and about as often as a blind choice among the three left (10.7 expected) in the other.
- **Without a sentence saying so, Qwen does not notice that the evidence is undecided.** It names a culprit in most NOSEP answers although "cannot tell" is on offer. In FP6 the same slot, together with a code-computed statement that the check cannot tell the candidates apart, gave "cannot tell" in 19 of 32. So the slot alone is not enough, and neither is the statement alone (FP5's format: 0 of 32). The comparison runs across two tests with different figures on the page.
- It does read the subtotals: the currency whose account matches is blamed once.
- The reasons for the wrong picks are figures that are nowhere on the page ("the bank's KRV settlement amount", "the bank's USD for ZANQ invoices is 814.47 less"): the group's gap is assigned to one member and then reported as that member's own.
- Self and auditor do not differ here, unlike in FP6.

## Gemma 4 26B (64 of 64 answers, 0 unparsed; score_gemma.txt)
G1 to G4 all met, G3 exactly at its threshold (16).

| two account subtotals, same length in both | right currency | another currency | "cannot tell" |
|---|---|---|---|
| SEP | 31/32 | 1/32 | 0 |
| NOSEP | 5/32 | 11/32 | 16/32 |

- The main result repeats: 31 against 5 right on the same number of figures. The matching currency is never blamed.
- Gemma notices the undecided evidence more often than Qwen without being told (16 against 5 of 32), mostly about its own run (11 of 16; as auditor 5 of 16; post hoc).

## Reading (both models)
A finer check helps when it separates the suspects: 60 of 64 right against 15 of 64. When it leaves three, an unprompted reader still names one in 43 of 64 answers, and 28 of those 43 are wrong. Whether a check separates can be computed before any model is asked, so code should decide it and withhold the question when it does not.
Limits: 16 episodes, one sample, two compressed models without reasoning, one fault per run, every fault raises the rate.
