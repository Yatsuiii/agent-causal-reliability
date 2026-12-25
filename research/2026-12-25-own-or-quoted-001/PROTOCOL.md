# FP9: own turns or a quoted log, own run or another's? (local open models, preregistered 2026-12-25, $0)
Why: in FP6 the agent asked about its own run said "cannot tell" when that was right (Qwen 30 of 32 over ENUM and VAGUE), and the auditor of the same run mostly named a culprit (8 of 32). The two prompts differ in two ways: the log is a conversation or a quoted text, and the run is said to be one's own or another agent's. FP9 crosses the two.
Items: FP6's 16 balanced faults, ENUM and VAGUE, 4 cells (fp9.py), 128 answers per model, one sample, temperature 0.7, no thinking. Qwen3.6 35B and Gemma 4 26B, scored alone. CANNOT_TELL is the right answer everywhere.

## Predictions, per model
- J1 (repeats FP6): CONV_OWN gives it at least 12 more times than QUOTE_OTHER (of 32 each).
- J2: the conversation cells give it at least 20 more times than the quote cells (of 64 each).
- J3: own and other differ by at most 8 (of 64 each).

## Readings, fixed now
- J1 to J3 met: the invented culprits come from reading a log as a text, not from judging someone else. "Self against auditor" comparisons that also change the form of the log (FP2, MT and most published ones that quote a transcript) then mix two things.
- J2 not met and ownership above 8: being told to audit another's work produces the faults. Both large: both contribute. J1 not met: FP6's gap was chance or depends on the session.
- The conversation form also carries a system prompt and the agent role; QUOTE_OWN keeps the instructions as text. So "form" means this whole difference.
Seen before: FP6 on Qwen, and 88 of 128 FP6 answers on Gemma (self 22 of 22, auditor 4 of 22).
