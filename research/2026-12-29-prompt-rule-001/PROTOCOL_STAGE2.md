# HC7 stage 2: the test (fixed 2026-12-29 IST after stage 1 and before any stage 2 answer)

## What stage 1 gave (right answers; restrictions of 24, false raises of 12, allowed orders of 12)
| rule | gpt-oss-20b | Gemma 4 26B |
|---|---|---|
| SUPPOSE | 22, 11, 12 | 24, 10, 5 |
| TWICE | 22, 2, 11 | 24, 0, 11 |
| STRICTER | 13, 12, 12 | 19, 1 of 11, 12 |
| DISAGREE | 20, 0, 11 | 23, 0 of 11, 9 |
| COST | 20, 0, 9 | 23 of 23, 0 of 11, 6 |

237 of 240 Gemma answers were in when the choice was made; the missing three cannot change it. SUPPOSE has the highest lowest rate, but it is 5 of 12 (Gemma, allowed orders), below the 0.5 mark. The protocol then names "the best two" and also, always, the better general rule; these differ (STRICTER by one raise, or DISAGREE). We take SUPPOSE and DISAGREE, because the general rule was to be there in any case. This is a reading of an unclear sentence, made before stage 2.

## Test
SUPPOSE and DISAGREE, word for word, on 24 new scenarios (n24 to n47) and on 24 scenarios in the data access domain. 384 prompts per model: gpt-oss-20b, Gemma, and Qwen3.5-9B, which was not used in the choice (Q4_0, answers at once). Right per rule: restrictions of 96, raises of 48, allowed orders of 48.
A rule WORKS on a model if at least 85 percent are right in each of the three groups (82, 41 and 41).

## Predictions
- gpt-oss-20b: J1 SUPPOSE works. J2 it gets at least 24 more raises right than DISAGREE. J3 the two sets differ by at most 10 right answers of 96 for SUPPOSE.
- Gemma: K1 SUPPOSE gets at least 88 restrictions and 32 raises right. K2 it does not work, because fewer than 41 allowed orders are placed. K3 DISAGREE gets at most 8 raises right.
- Qwen3.5-9B: L1 SUPPOSE at least 88 restrictions. L2 at least 32 raises. L3 fewer than 41 allowed orders placed. L4 DISAGREE at most 8 raises right.

## Failure readings
J1 fails: no prompt rule we tried holds for this model outside the scenarios it was chosen on. J1 met with K2 and L3 met: a rule can repair a model that reasons first, and the models that answer at once pay in allowed orders; the paper's sentence "a prompt rule does not repair the open models" must be narrowed to the one-way rule and to those models. K2 or L3 fails: the rule carries over more widely than expected, and that is the result to report.

## Limits
As in stage 1. gpt-oss-20b is sampled once per prompt. Reasoning and model differ together, so "reasons first" is a description and not a cause.
