# Looking for a second model family that can do the task (2026-12-25, CPU, $0)
screen.py: 18 development cases (seed sf-dev, no end-date cases; never scored), change in view. Bar before a scored run: stale memory UNSUPPORTED at least 14 of 18 and amended memory SUPPORTED at least 14 of 18.
| model | stale UNSUPPORTED | amended SUPPORTED | |
|---|---|---|---|
| tiiuae/Falcon3-10B-Instruct | 2 | 15 | fails |
| microsoft/phi-4 | 16 | 18 | passes |
Ministral-3-8B: the main repository holds scaled 8-bit weights that this engine does not read; not screened.
Phi-4 failed IG2's gate (24 of 36), but 7 of its 12 misses were end-date cases, which these sets leave out, so it was screened next and passes.
