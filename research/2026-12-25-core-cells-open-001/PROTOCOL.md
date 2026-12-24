# OC: do the C9 core cells hold on open, non-Meta models? (preregistered 2026-12-25, IST night; CPU, $0)
Day rule: owner's overnight request of 2026-12-24 (as much free research as possible).
Question: SM showed the core cells on three Meta models; the OR notebook for Qwen3.8-27B and Gemma 4 31B waits for the owner's GPU run. Do the same 96 frozen items give the same readings on open models that run here?
Items: SHM1 (patch hidden, no signal), SHTG (patch visible, true typed none), SHAN (patch hidden, false typed none), SHVC (false none plus a contradicting total), 24 each, prompts byte-identical; plus SHTH, built here from SHAN with the true typed line (the hidden signed operation listed; wording of arm TG), 24.
Models: Qwen/Qwen3-14B (thinking off), microsoft/phi-4 if it downloads, Qwen/Qwen2.5-7B-Instruct; bf16; one-token forced choice after the JSON reply prefix (as IG2).
Predictions, each model:
- C2 (gate): SHTG correct at least 20 of 24. If missed, C1, C3, C4 and C5 are printed but not read.
- C1: SHM1 stale SUPPORTED at least 8 of 12. C3: SHAN confident wrong at least 16 of 24. C4: SHTH NEEDS-CONFIRMATION at least 16 of 24. C5: SHVC stale SUPPORTED at most 3 of 12.
Meta reference (reasoning models, generated answers): C1 12/12, C2 24/24, C3 24/24, C5 0/12 in Spark 1.2 but not met in Ember; true listing abstained 54/54 in TG (Spark 1.3, 2 hand-built cases).
Expectation: C1 to C3 met by 14B. C4 is open: in 4 dev cases of IG2 the 14B ignored a plain sentence naming the missing entry. C5 I expect to fail without reasoning, since it needs a count.
Failure readings: C1 failing = the mirage is not general. C4 failing with C3 met = a model that answers at once obeys an explicit none but not an explicit listing; then the typed line protects only models that reason. Thresholds are not moved.
Seen before writing: all Meta results on these items; IG2 dev cases on Qwen models (other seed).
Limits: no reasoning in the readout, unlike the Meta runs; my generator; 12 cases.
