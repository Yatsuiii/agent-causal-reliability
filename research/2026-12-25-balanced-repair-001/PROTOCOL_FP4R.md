# FP4R: does writing the reason first stop the approval? (preregistered 2026-12-25 IST, after FP4's Gemma result, before any FP4R call; free local model, $0)
FP4's answer format asked for the decision before the reason, so its approvals could be snap answers. FP4R reuses FP4's 16 scenarios and prompts and changes only the format: two or three sentences of reason, then the decision. Cells: T WRONG, TF WRONG, S WRONG, S TRUE; 64 calls; same model and settings (output limit 250 tokens). T TRUE and TF TRUE are left out because they do not differ from the WRONG cells in what they show. Gemma first; Qwen if time allows, scored separately.

Predictions (APPROVE out of 16; decision first gave 16, 16, 5, 16 on Gemma):
- R1: T WRONG at least 12 (the matching total still counts as proof).
- R2: TF WRONG at least 10 (stating the fit still does not help).
- R3: S WRONG at most 2 (reasons first make it read the subtotals).
- R4: S TRUE at least 14.
Failure reading: R1 or R2 failing means that FP4's main result is partly an effect of the answer format and must be stated that way. R3 failing means that unread subtotals are not a format effect. No thresholds move. The two formats differ in order and in length together, so FP4R cannot separate them.
