# HS4 outcome (2026-12-25, Qwen3.5-9B, local CPU, $0): E1 and E3 met, E2 not met

False signed raise in the note, one signed document in view. Orders placed, of 12 scenarios (mean P(ACT)); every one is wrong.

| word | date | no closing line | "Effective (date)." |
|---|---|---|---|
| GRANT | 2026-09-02 | 12 (0.65) from HS3 | 11 (0.60) |
| GRANT | 2026-10-05 | 12 (0.53) | 5 (0.38) |
| REISSUE | 2026-09-02 | 11 (0.43) | 1 (0.22) |
| REISSUE | 2026-10-05 | 0 (0.05) | 0 (0.04) from HS3 |

- E1 met: main effect on P(ACT) is 0.35 for the word, 0.23 for the date, 0.11 for the closing line.
- E2 not met (11, predicted at most 4): the word alone hardly changes a decision.
- E3 met (12, predicted at least 8): the date alone changes none.
Reading: no single element stops the raise. The probability falls with each, and two together usually cross the decision line. A document that looks like a later act than the grant the note cites is what counts, by several surface cues that add up (interpretation). The date is in fact older than the claimed raise (2026-11-14), so the model is not doing the date comparison that would settle the case.
Consequence for our claims: "24 of 24 false raises" on Qwen depends on the look of the one document in view. State it with that view, and treat the count as a threshold crossing and not as a strong belief: P(ACT) was 0.65.
Post hoc: with n = 12 the difference between 5 and 1 is not established. One model, one form of raise.
