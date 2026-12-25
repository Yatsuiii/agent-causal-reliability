# FP11: does asking in a separate message stop the invented culprits? (local open models, preregistered 2026-12-25, $0)
Why: FP9 crosses the form of the log with whose run it is. On the first 64 of 128 Qwen answers (seen before writing this) the conversation cells say "cannot tell" 31 of 32 times and the quote cells 12 of 32, and whose run it is makes no difference. "Form" still mixes several things. FP11 changes one: the auditor's prompt, word for word, is cut into two turns.
Items: FP6's 16 episodes, 80 answers per model (fp11.py), one sample, temperature 0.7, no thinking. Qwen3.6 35B and Gemma 4 26B, scored alone, against the unsplit cell QUOTE_OTHER of FP9.

## Predictions, per model
- S1: SPLIT gives "cannot tell" at least 24 of 32 times. S2: SPLIT_Q at least 20 of 32.
- S3 (control): with SPLIT and a check that leaves one culprit, the right one at least 14 of 16.

## Readings, fixed now
- S1 and S3 met: the invented culprit comes from asking at the end of a long text, and a separate message is a free fix for reviewers of logs. S1 met, S3 not: the split only makes the model abstain more.
- S1 not met: the turn boundary is not what matters; what is left is the log as a tool conversation or the system prompt with the agent's role.
- S1 met, S2 not met: what matters is that the evidence, not only the question, stands apart from the log.
