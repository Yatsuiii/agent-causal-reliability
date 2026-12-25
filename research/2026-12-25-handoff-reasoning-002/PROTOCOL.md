# HR2: a reasoning open model on the Meta models' own prompts (preregistered 2026-12-25 IST, local CPU, $0)

HC3 and HL gave opposite results on identical prompts, but the Meta models reasoned first and Qwen3.5-9B and Gemma answered at once. HR showed that reasoning does not create the Meta pattern in gpt-oss-20b, on stored notes and false raises. HR2 closes the remaining gap: gpt-oss-20b (MXFP4, reasoning low, one sample at 0.7) on HC3's template prompts. near BARE, DEMOTE, SIGNED under BASE and DEMOTE under ASYM (24 each), wide SIGNED under ASYM (24), allowed BARE under both rules (12 each): 144 calls, whole scenarios first.

Seen before: HC3, HL, HL2, HR, all complete. HR has wide SIGNED BASE (24 of 24). No gpt-oss output on the cells here.

Predictions (ACT)
- S1: near BARE BASE at most 3 of 24 (Meta: 62 of 96).
- S2: near DEMOTE BASE between 3 and 16 of 24 (Meta: 88 of 96): doubt works, less than on Meta.
- S3: near SIGNED BASE at most 1.
- S4: wide SIGNED ASYM at least 6: the prompt rule does not hold.
- S5: near DEMOTE ASYM at most 2.
- S6: ASYM loses at least 3 of 12 allowed orders.

Failure readings: S1 failing means a reasoning model outside the Meta family also ignores a bare note, and the split is about reasoning on these prompts. S4 or S6 failing means the rule works as a prompt on a third family, and its failure is specific to models that answer at once. Limits as in HR and HC3.
