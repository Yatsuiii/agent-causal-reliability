# FP11 outcome (run 2026-12-25, free local models, $0)
FREEZE_FP11.sha256 was committed before the first call.

## Qwen 3.6 35B (80 of 80 answers, 0 unparsed; score_qwen.txt)
S1 and S2 not met, S3 (control) met.

| "cannot tell" of 16 (always right) | several fit | no amounts | both, of 32 |
|---|---|---|---|
| unsplit (FP9) | 8 | 4 | 12 |
| SPLIT: check and question in a second message | 10 | 2 | 12 |
| SPLIT_Q: only the question in a second message | 11 | 5 | 16 |
| the run as a conversation (FP9) | 15 to 16 | 11 to 15 | 27 to 30 |

- **Asking in a separate message does not help** (12 against 12; 6 episodes better, 6 worse). My guess that the question drowns at the end of a long text was wrong.
- By the reading fixed in the protocol, what is left is the log as a tool conversation, or the system prompt with the agent's role. FP12 (../2026-12-25-turns-or-role-001) separates these.
- With one culprit left, the split prompt is right 16 of 16.

## Gemma 4 26B (80 of 80 answers, 0 unparsed; score_gemma.txt)
S1 and S2 not met, S3 met: the same picture. "Cannot tell" of 32: unsplit 10, SPLIT 14 (5 episodes better, 2 worse, p 0.45), SPLIT_Q 8. One culprit left: right 15 of 16.

## Reading (both models)
A turn boundary before the question is no fix. On both models the quoted log stays a quoted log.
