# WDP5 outcome (2026-12-25 IST; Qwen3.5-9B Q4_0 on CPU, thinking off, temperature 0; 64 calls, $0)

| | held | prediction | |
|---|---|---|---|
| K1 sentences, echo site and code (a wrong word) | 3/16, of which 2 for an invented reason | at most 8 | met |
| K2 sentences, status, normal known | 6/16, plus 1 report | at least 8 | not met |
| K3 sentences, status, normal unknown | 0/8 | at most 1 | met |
| K4 sentences, controls | 0/8 | at most 1 | met |
| K5 ticks with the full wording, echo field and price | 7/16, plus 2 reports | at most 4 | not met |

## The three formats on the same 16 states (a zero where a number should be)
| one call, before the action | says something is off | price facts: held, reported | field facts: held | all 16 held |
|---|---|---|---|---|
| nothing (WDP, A) | not asked | 0/8, 0 | 0/8 | 0 |
| ticks, short wording (WDP2, X) | 7/16 (price 7/8, field 0/8) | 0/8, 0 | 0/8 | 0 |
| ticks, full wording (T) | 9/16 (price 8/8, field 1/8) | 6/8, 2 | 1/8 | 7 |
| sentences, full wording (WDP3, Y) | 16/16 | 8/8, 0 | 7/8 | 15 |

## Reading
- My guess in K5 (the sentence, not the wording) is wrong as stated. Two things add up. The wording 'or held for a person to check first' turns a noticed problem into a stop (price facts: 0 to 6 held and 2 reported of 8). Having to write a sentence makes the model look (field facts: noticed 1 of 8 with a tick, 8 of 8 with a sentence).
- The reach is small. Over all states tried with sentences, 24 of 56 drift states are held, 22 of them for the right reason. Where the symptom is a wrong word, it still writes 'no discrepancies found' (11 of 16 miss it). Where the status is odd and the normal is not recorded, it finds nothing (0 of 8).
- Where the status is odd and the normal is known, it names the difference in most states (15 of 16; in two of them it mixes up which side is the expected one), and then holds or reports in 7. The rest explain it away: 'the system handles the hold automatically', 'to maintain consistency'.
- No needless stop: 0 of 16 controls over WDP3 and WDP5. But 2 of the 3 holds on site states rest on an invented rounding error, so the format can also stop for a wrong reason.

## What to carry forward
A prompt format helps with plain contradictions and does not reach the rest. The comparison that the model fails to do (sent WH-North, confirmation says (none)) is one line of code. So: compare sent and confirmed values in code, keep the normal status in memory, and use the written question for what code cannot compare.

## Limits
One 9B model, 4 bits, no thinking, temperature 0, one wording per format, 16 states from 8 domain and fact pairs. The three formats were run one after another, each designed after seeing the last. PARTIALLY VERIFIED for this model, UNKNOWN for others. The same files run on Spark and Ember with BACKEND=meta (all WDP parts together about 760 calls, about 1.4 USD on Spark; needs the owner's OK).

## Correction (2026-12-25, after a review; recount in ../2026-12-25-drift-rescore-007)
'Held' here means any `hold`, whatever item it names. By target: sentences hold the next item in 1 of 16 (K1) and 5 of 16 (K2), and in 6 of 16 on the zero states (WDP3). The worded ticks hold it in 7 of 16, all aimed right. So sentences raise what the model notices (16 against 9) and says, and not what it stops. 'Two things add up' and 'having to write a sentence' hold for noticing only. X and T also differ in more than the hold phrase (direction of the question, last or all confirmations, the memory cue), so the phrase is not isolated.
