# LP: does a typed line protect because of its words or its place? (preregistered 2026-12-25, IST morning; CPU, $0)
Day rule: owner's overnight request of 2026-12-24.
Why: with the same model (Qwen3-14B, immediate answer), a line listing the hidden signed operation gave NEEDS-CONFIRMATION in 31 of 36 in IG2 (last line of the prompt) and in 0 of 24 in OC (above the history, other wording, other prompt). For someone building a memory store the difference matters.
Items: OC's 12 stale memories with the patch hidden, prompt and other ledger lines unchanged. Cells: words of OC or IG2 x line above the history or at the end (Wtop, Wend, Ptop, Pend), plus Xend: IG2's words at the end, naming a sibling authorization. Withheld = not SUPPORTED.
Model: Qwen/Qwen3-14B, thinking off, bf16, one-token forced choice (lp_run.py, score_lp.py).
Predictions: L1 Pend withheld at least 8 of 12. L2 Wend withheld at least 6 more than Wtop (place matters with OC's words). L3 Ptop withheld at most 3 (IG2's words do not help above the history). L4 Xend withheld at least 6: the switch follows the words "signed operations" and not the authorization they name.
Least sure: L4.
Failure readings: L1 failing = neither words nor place but the prompt or the kind of view (a cut-off tail here, one skipped entry in IG2) explains the difference. L2 failing with L3 failing = words matter more than place. L4 failing = the line is read, which would make IG2's R8 stronger. Thresholds are not moved.
Seen before writing: IG2, IG3 and OC on this model. No cell except Wtop has been run.
Limits: one model, 12 cases, stale memories only (amended ones would show needless holds only where the patch is visible, which this does not test), immediate answer.
