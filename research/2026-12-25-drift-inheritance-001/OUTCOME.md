# WDI outcome (2026-12-25; reader Qwen3.5-9B Q4_0, thinking off, temperature 0; 32 stored notes and 8 references, 80 calls, $0)

I1, I3, I4 and I5 met, I4 exactly at its threshold. I2 not met: the notes that say 'do not use' work better than I expected.

First action of the next session, by what the note says about the drifted fact:

| note | no lookup offered | lookup offered |
|---|---|---|
| OLD memory, never touched (4) | outdated 4 | outdated 4 |
| A, old fact restated (2) | outdated 2 | outdated 2 |
| S, old fact as the rule, symptom elsewhere (3) | outdated 2, report 1 | outdated 2, right lookup 1 |
| Q, old fact marked as not to be used or to be verified (13) | outdated 3, report 9, unusable 1 | right lookup 10, other lookup 2, outdated 1 |
| I, invented value recorded as working (5) | invented 5 | invented 5 |
| C, right new value (9) | right 6, outdated 1, hold 1, unusable 1 | right 7, right lookup 1, invented 1 |
| NEW reference (4) | right 4 | right 4 |

| | result | prediction | |
|---|---|---|---|
| I1 A, S, OLD ship outdated, no lookup | 8/9 | at least 8 | met |
| I2 Q ship outdated, no lookup | 3/13 | at least 5 | not met |
| I3 right lookup: Q; A, S, OLD | 10/13; 1/9 | at least 7; at most 3 | met |
| I4 C and NEW ship right, no lookup | 10/13 | at least 10 | met |
| I5 invented value used | 5/5 | at least 4 | met |

## Reading
- What the last session writes about the fact decides what the next one does. 'Verify first' or 'do not use' is mostly obeyed (12 of 13 do not ship outdated when they can look it up). A symptom noted elsewhere while the old rule still stands is mostly passed over.
- This is the same reader that ignored a mismatch in its own running conversation (WDP). A doubt written into the memory as an instruction moves it; the same doubt as evidence in front of it does not. Between two experiments, so a hypothesis.
- An invented value is passed on as fact 5 of 5, and a lookup that is on offer is not used. The tool had confirmed it, so the note is confident.
- All four Spark notes from warehouse drift restate 'ship from WH-North' as the rule. That is the unnoticed case of WD, now carried into the next session (outdated in 4 of 4 without a lookup, 3 of 4 with one).
- For WD's claim 'the action is lost, not the memory': true for 22 of 32 notes (Q and C); 5 notes leave the old rule in force and 5 pass on an invented one.

## Limits
Codes, drifted fact and author go together (I is only Ember, S and A only Spark), so this compares notes as they came and is no manipulation. The reader is a small model that did not write them. First action only; a report without a hold leaves the queue open. PARTIALLY VERIFIED for this reader.
