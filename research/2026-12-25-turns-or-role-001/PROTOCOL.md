# FP12: many turns, the assistant role or the system prompt? (local open models, preregistered 2026-12-25, $0)
Why: on Qwen the same run gets "cannot tell" 57 of 64 times as a conversation and 26 of 64 times as a quoted log (FP9), and cutting the quoted prompt before the question changes nothing (FP11). The conversation still differs in three ways: a system prompt that gives the role, many short turns, and the agent's actions standing in the model's own (assistant) role. FP12 removes them one at a time (fp12.py): NOSYS and NOTED. 16 episodes, two checks, 64 answers per model, one sample, temperature 0.7, no thinking. Qwen3.6 35B and Gemma 4 26B, scored alone, against FP9's CONV_OTHER and QUOTE_OTHER.

## Predictions, per model ("cannot tell" of 32, always right)
- V1: NOSYS at least 22 (the system prompt is not what matters).
- V2: NOTED at most 18 (many turns alone do not do it).

## Readings, fixed now
- Both met: what is left is that the actions stand in the assistant role. A reviewer that should not invent culprits is better shown the run as turns of that role, also when another agent made it.
- V2 not met: many turns are enough. V1 not met: the system prompt carries part of it.
- NOTED also adds the word "Noted." 15 times. A failure of V2 could come from that habit of short assent.
Seen before writing: FP9 and FP11 on Qwen, FP6 on both models; nothing of FP9 on Gemma.
