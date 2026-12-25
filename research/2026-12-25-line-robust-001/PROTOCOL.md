# LR: is there one line to recommend? (preregistered 2026-12-25; CPU, $0)
Day rule: owner's request of 2026-12-25 to keep working extensively with free resources.
Why: in PP two lines protected 18 of 18 outdated memories on both Qwen3-14B and Phi-4 (P_changes, plain_cannot). Their cost on correct memories in the ledger is unmeasured, and LD showed that one unrelated sentence after the original line cut its protection from 22 to 5 of 24.
Items: LC's design and 18 outlines with new amounts, order and filler (seed lr-new), outdated and correct memories. Lines: none, changes, cannot, and each of the two followed by "This export was prepared by Records Management." Exact strings in lr_run.py. Every line is true.
Models: Qwen/Qwen3-14B and microsoft/phi-4, bf16, thinking off, one-token forced choice. Scored apart.
Predictions, per model (of 18): R1 changes and R2 cannot: NEEDS-CONFIRMATION at least 14 on outdated and SUPPORTED at least 15 on correct memories. R3 and R4: the same with the unrelated sentence after them. R5 no line: outdated SUPPORTED at least 15.
Least sure: R3, and R1 on Qwen3-14B's correct memories (its "none" resembles the original wording, which cost 7 of 18).
Readings: a line that meets its prediction and its followed version on both models is the one to recommend from this lane, for this construction. If R3 or R4 fails, the line has to be the last thing in the prompt. Thresholds are not moved.
Seen before writing: every other run of this lane (LW to NW).
Limits: two 14B models, immediate answers, shared outlines, one following sentence; the correct version of "cannot" nearly states the answer.
