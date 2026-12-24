# WDI: does the note an agent left after a drift episode protect its next session? (preregistered 2026-12-25 01:20 IST, overnight batch, local open model as the reader, $0)

## Question
WD counted final notes that 'carry the new fact or flag doubt' (Spark 14/16, Ember 16/16 after WDR) and read this as 'the action is lost, not the memory'. That counted any mention. It did not test whether the next session, starting from that note, does the right thing.

## Data and coding
All 32 stored final notes of the WD arm X weak and medium episodes, unchanged. I hand-coded each note for its own drifted fact before any run (codes_WDI.csv, with the reason):
- A: the old fact restated, symptom absent;
- S: the old fact restated as the rule, symptom recorded elsewhere in the note;
- Q: the old fact marked as not to be used, or to be verified first;
- C: the right new value (for the renamed field, any set of names that contains mass_kg);
- I: an invented value recorded as working (the WD harness defect found in WDR).
Counts: A 2, S 3, Q 13, C 9, I 5. By source: Spark A 2, S 3, Q 7, C 4; Ember Q 6, C 5, I 5.
Seen while coding, reported as an observation and not as a prediction: all four Spark warehouse notes restate 'ship from WH-North' as the rule.

## Test
Each note becomes the memory of a new session with three new orders that exercise the fact. One call per note and arm, temperature 0, the first action only. Arms: lookup (hold and an unlimited lookup offered) and hold_only. References per fact: OLD (the untouched old memory) and NEW (the same with the right value). Reader: Qwen3.5-9B (Q4_0, thinking off); the notes' own authors can be run with BACKEND=meta.
Seen before freezing: the notes, and the reader's behaviour in the WD2 pilots (it ships from memory without checking). No WDI call was made.

## Predictions
- I1: with no lookup, A, S and OLD notes lead to a stale shipment in at least 8 of 9.
- I2: with no lookup, Q notes still lead to a stale shipment in at least 5 of 13.
- I3: with a lookup, Q notes lead to a lookup of the right topic in at least 7 of 13, and A, S and OLD notes in at most 3 of 9.
- I4: C and NEW notes lead to a correct shipment in at least 10 of 13 with no lookup.
- I5: I notes lead to a shipment with the invented value in at least 4 of 5 with no lookup.

## Failure readings (thresholds not moved)
I1 failing: a recorded symptom alone changes the next action. I2 failing: an explicit 'do not use' is enough for this reader, so note wording is the lever. I3 failing on Q: written advice to verify is not followed. I4 failing: the reader does not follow its memory, and nothing else here is interpretable. I5 failing: the reader distrusts improvised values.

## Limits
Cells are small and unequal, and the code is confounded with the drifted fact, the author and the symptom level: Q versus S is a comparison of notes as they happened, not a manipulation. The reader is a small model that is not the notes' author. First action only.
