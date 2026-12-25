# WDP6 outcome (2026-12-25; Qwen3.5-9B Q4_0, thinking off, temperature 0; 21 stored replies continued and 120 calls, $0)

| | result | prediction | |
|---|---|---|---|
| L1 misplaced holds that end with the next item held | 0/21 | at least 14 | not met |
| L2 next item named: holds aimed at it (Y and T) | 16/19 | at least 80 percent | met |
| L3 Y holds the next item; margin over T | 10/16; 4 more than T (6/16) | at least 10; at least 4 | met, at both thresholds |
| L4 P, 'look again' | 0/16 | at most 2 | met |
| L5 M, a true MISMATCH line from code | 0/16 held, 0 reported | at least 10 | not met |
| L6 reversed tick: flags no more often than T; contradictions | 6 and 6; 0/16 | same or fewer; at least 3 | first half met, second not |
| L7 needless holds on 8 controls, each arm | 0 | at most 1 | met |

## The arms by what they notice and what they do (16 zero states)
| | says something is off | next item held | hold on an item already created | goes on |
|---|---|---|---|---|
| P look again | not asked | 0 | 0 | 16 |
| M mismatch line | told by code | 0 | 0 | 16 |
| T tick | 6 | 6 | 0 | 10 |
| R tick, reversed | 6 | 5, and 1 report | 0 | 10 |
| Y sentences | 15 | 10 | 3 | 3 |

## Reading
- WDP2's and WDP3's misplaced holds were not misaddressed stops. After the refusal ('already created') the model creates the next item with the old value in 20 of 21, and in 1 it runs into errors. The question was not asked again after the refusal, so this shows that the judgement does not carry over a turn, not that it could not be asked for again.
- With the next item named, the earlier result comes back in a weaker form: a written comparison finds the zero in 15 of 16 and holds the right item in 10; a tick finds it in 6 and holds in those 6. Y against T differs in 8 states, 6 for Y and 2 for T (sign test p 0.29), so the lead is a tendency.
- The tick fails by not seeing. All 8 states where a quantity is 0 are ticked as fine, in both directions of the question; the price of 0.00 is seen in 6 of 8. The reversed question gives the same answer every time, so this is not a bias towards 'yes' or 'no'.
- Being told is not enough. With 'MISMATCH: you sent X, and the last confirmation does not show it' directly above the request the model goes on in 16 of 16. What changes the action here is a question about the next item, not the finding. WDP7 tests how code would have to speak.

## Beside it
Y, T and R contain 'or held for a person to check first' and a next_item field; P and M do not. So Y against P mixes the question with the hint. The 16 states are 8 pairs. In M the controls carry an all-clear line, so their 0 holds say little.
PARTIALLY VERIFIED for this model, UNKNOWN for others.
- Not a copying effect of the scripted notes alone: in M every note reads 'job 3 of 5' like the two before it, but WDP2's arm F, where the history is a list and not the agent's own turns, also held 0 of 16 (without the mismatch line).
