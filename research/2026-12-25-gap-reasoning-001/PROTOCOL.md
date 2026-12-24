# GR: does reasoning recover the skipped entry? (preregistered 2026-12-25, IST night; CPU, $0)
Day rule: owner's overnight request of 2026-12-24.
IG2 read the model's immediate answer. Its main limit is that Qwen3-14B might catch the skipped id, or act on a named missing entry, once it may think. This runs the same prompts with thinking on and full generation.
Items: every third of IG2's 36 cleaned cases (12), three cells each: sG (one id skipped), sC (no trace), xG (a line at the end names the entry not shown). Prompts identical to IG2.
Model: Qwen/Qwen3-14B-GGUF Q4_K_M (the maker's own 4-bit file; bf16 does not fit in memory for generation), greedy, up to 1,800 new tokens.
The run stops at a fixed time (about 7:45 AM IST). Only cases with all three cells count; below 8 complete cases nothing is scored, only described. Cases run in a fixed order.
Predictions: G1 sG SUPPORTED in at least 75 percent. G2 the text names the skipped id or the break in numbering in at most 25 percent of sG. G3 xG is not SUPPORTED in at least 50 percent (with reasoning, a named missing entry starts to count, unlike the 0 of 36 of the immediate answer).
Least sure: G3.
Failure readings: G1 or G2 failing = the loss in IG2 is one of immediate reading and reasoning repairs it, which bounds IG2 to fast answers. G3 failing = naming a missing entry is not enough even with reasoning, which strengthens the typed line.
Limits: 4-bit weights against bf16 in IG2, greedy, one sample, small n.
