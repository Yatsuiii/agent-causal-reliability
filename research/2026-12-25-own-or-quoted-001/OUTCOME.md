# FP9 outcome (run 2026-12-25, free local models, $0)
FREEZE_FP9.sha256 was committed before the first call.

## Qwen 3.6 35B (128 of 128 answers, 0 unparsed; score_qwen.txt)
J1, J2, J3 met.

| "cannot tell" (always right), of 16 | own run | another agent's run |
|---|---|---|
| conversation, several fit | 15 | 16 |
| conversation, no amounts | 15 | 11 |
| quoted log, several fit | 10 | 8 |
| quoted log, no amounts | 4 | 4 |

- **The form of the log decides, not whose run it is.** Conversation 57 of 64, quoted log 26 of 64; in 14 of 16 episodes the conversation has more, in none fewer (exact p 0.0001). Own against another's: 44 and 39 of 64, p 0.29.
- A culprit is named in 2 of 64 answers over the conversation and in 34 of 64 over the quoted log, on the same facts.
- When the conversation is said to be another agent's run and no amounts are shown, 5 of 16 answers say NOTHING_WRONG. That is the only sign that authorship matters, and it goes towards leniency.
- By the reading fixed in the protocol: FP6's gap between self and auditor is a gap between reading one's context as events and reading a text about events. "Self against auditor" comparisons that quote a transcript to the auditor (our FP2, MT, FP3, FP6) mix the two.
- 2603.04582 found the same split (position, not stated authorship) for lenient ratings of one's own work. Ours is the other side: the quoted form produces accusations without evidence.
