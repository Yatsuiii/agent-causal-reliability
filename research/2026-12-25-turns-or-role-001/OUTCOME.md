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

## Qwen 3.6 35B (64 of 64 answers, 0 unparsed; score_qwen.txt)
V1 met. V2 not met, by one answer (19, needed at most 18).

| "cannot tell" of 16 | several fit | no amounts | both, of 32 |
|---|---|---|---|
| conversation (FP9) | 16 | 11 | 27 |
| NOSYS | 15 | 10 | 25 |
| NOTED | 13 | 6 | 19 |
| quoted log (FP9) | 8 | 4 | 12 |

- The system prompt is not needed (25 against 27).
- Many turns fall halfway: more than the quoted log (10 episodes better, 4 worse, p 0.18), fewer than the conversation (8 against 3, p 0.23). With 16 episodes neither step is settled.

## Reading (both models)
1. The system prompt is not what matters, on either model.
2. That many turns do not help holds for Gemma. On Qwen they may do about half of it. So "the actions must stand in the model's own turns" is supported on Gemma and open on Qwen.
3. In practice: a reviewer that should not invent culprits is better shown the run as a conversation than as a transcript (Qwen 27 against 12, Gemma 23 against 10 of 32, both told that another agent made the run). That was tested for this failure only. The same form is known to make models lenient towards the actions in it (2603.04582), so it is not a general recommendation.
Limits: 16 episodes, one sample, "Noted." repeated 15 times may itself push towards assent.
