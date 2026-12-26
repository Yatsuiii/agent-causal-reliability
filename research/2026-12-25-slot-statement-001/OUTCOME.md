# FP8 outcome (run 2026-12-25 and 26 UTC, free local models, $0)
FREEZE_FP8.sha256 was committed before the first call.

## Gemma 4 26B (96 of 96 answers, 0 unparsed; score_gemma.txt)
E1, E3, E4 met, E2 not met.

| "cannot tell" of 16 (always right) | own run | auditor of a quoted log | both, of 32 |
|---|---|---|---|
| NONE: totals and the choice only | 13 | 6 | 19 |
| LIST: plus the currencies that fit, with the rates needed | 2 | 3 | 5 |
| FULL: plus "The check cannot tell these N apart." | 15 | 4 | 19 |

- **A list of suspects makes it worse.** Adding code's list of every currency that would explain the gap takes the right answer from 19 to 5 of 32 (17 pairs lost, 3 gained, exact p 0.003). One more sentence, that the check cannot tell them apart, brings it back to 19.
- E2 missed: the choice alone already gives 19 of 32, so my reading of FP7 on Qwen ("the slot alone is not enough") does not carry over to Gemma. My picture of the steps (nothing, a little, enough) was wrong in the middle.
- Why, post hoc from the 27 reasons that name a culprit after the list: most take one candidate, note that its rate closes the gap, and stop ("if the ZANQ rate had been 3.850718 instead of 4.262101, the total would match exactly"). One says that only its candidate does, with three others on the page. The first currency of the list is chosen in 14 of 27 (6, 5 and 2 for the second to fourth).
- This is the step seen in the approval tests (FP4C, FPR): a match is taken as proof. The list hands the model a match to find.
- The rows repeat the 16 episodes across roles, so the p values are a guide only.
- Design rule for checks written in code: do not print the candidates without saying what they do not settle, or keep them out of the prompt.

## Qwen 3.6 35B (96 of 96 answers, 0 unparsed; score_qwen.txt)
E1 to E4 all met.

| "cannot tell" of 16 | own run | auditor of a quoted log | both, of 32 |
|---|---|---|---|
| NONE | 1 | 0 | 1 |
| LIST | 3 | 1 | 4 |
| FULL | 14 | 5 | 19 |

- Here the choice alone does nothing and the list adds nothing (4 pairs gained, 1 lost, exact p 0.38). The sentence does it all: 17 pairs to 2 against LIST.
- **The harm of the list is not shown on Qwen.** It starts at 1 of 32, so there was nothing left to lose.

## Reading (both models)
1. The same on both: with a list of suspects and no word on what it does not settle, a model names one of them (27 of 32 on Gemma, 28 on Qwen). One sentence, "The check cannot tell these apart", raises "cannot tell" from 5 and 4 to 19 and 19 of 32. Neither model draws that conclusion from the list, although three or four fitting currencies stand in it.
2. That the list makes things worse than no list holds for Gemma only.
3. Even with the sentence, the auditor of a quoted log follows it in only 4 and 5 of 16.
Limits: 16 episodes used in both roles, one sample, two compressed models without reasoning.
