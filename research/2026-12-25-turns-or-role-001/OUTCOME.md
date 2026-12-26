# FP12 outcome (run 2026-12-25, free local models, $0)
FREEZE_FP12.sha256 was committed before the first call.

## Gemma 4 26B (64 of 64 answers, 0 unparsed; score_gemma.txt)
V1 not met, by one answer (21, needed 22). V2 met.

| "cannot tell" of 16 (always right), run said to be another agent's | several fit | no amounts | both, of 32 |
|---|---|---|---|
| conversation (FP9) | 7 | 16 | 23 |
| NOSYS: conversation without a system prompt | 7 | 14 | 21 |
| NOTED: quoted steps, one per message, each answered "Noted." | 5 | 2 | 7 |
| quoted log in one message (FP9) | 7 | 3 | 10 |

- **Many turns do not help.** The quoted log cut into about 15 turns does no better than in one piece (4 episodes better, 7 worse) and worse than the conversation (0 against 11, exact p 0.001).
- The system prompt is not needed either: 21 against 23, 3 episodes better, 4 worse. V1 is a miss by its fixed threshold, but the threshold sat one below the cell it is compared with.
- What is left is that the agent's actions stand in the assistant role. They are then read as something done, and not as a text to be searched for an error. That last sentence is an interpretation and was not tested.
- With several candidates on the page the four forms hardly differ on Gemma (5 to 7 of 16): there the label "another agent" decides (FP9: 16 against 7). The form matters when no amounts are shown.
