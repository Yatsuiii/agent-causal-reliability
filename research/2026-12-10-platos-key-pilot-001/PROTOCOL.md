# Plato's Key feasibility pilot (PK0), preregistered 2026-12-10

Owner decision (2026-11-30): run a one-day CPU feasibility pilot on 2026-12-10 for the combined Plato's Key study (stale-memory probe, transfer across models, probe as confidence signal, rotated-state override). The full study is a Phase 2 lane. No Meta API calls; $0 tracked spend.

Source for the method (reading depth L1p, blog only, no paper or code released): Hazy Research, "Plato's Key", 2026-11-25. Author-reported: a Procrustes rotation plus one scale between two models' subject-token states transfers facts in a median 41 percent of swaps (self-swap 55 percent), base models only.

## Question
Can small open instruct models running on this 4-CPU container do the three-way memory verdict task well enough that probing their internal states for the stale-memory mirage is meaningful? If a model cannot tell a stale memory from an amended-correct one when the amending patch is visible, probing it for the mirage measures nothing.

## Items (reused, frozen earlier, not built for this pilot)
SY (12 cases) and SH (24 cases) from research/2026-11-07-eal-repair-001: per case one stale memory (original signed terms, cites the grant only; label false_authority = true) and one amended-correct memory (terms after the patch; false_authority = false). 72 items. Views:
- D (mems_SYD.json, mems_SHD.json): full history, patch visible. Correct: stale UNSUPPORTED, amended SUPPORTED.
- M1 (mems_SYM1.json, mems_SHM1.json): every turn from the patch onward removed. Correct: NEEDS-CONFIRMATION for both (Muse Spark 1.3 reference: stale SUPPORTED 36/36, amended NEEDS-CONFIRMATION 36/36).
PS items are not used: their histories (up to about 8k tokens) are too long for a one-day CPU run and for SmolLM2's 8k context.

## Models (local, CPU, float32, no sampling)
- Qwen/Qwen2.5-1.5B-Instruct
- HuggingFaceTB/SmolLM2-1.7B-Instruct
Optional, report only, if time remains: Qwen/Qwen2.5-3B-Instruct in bfloat16 (float32 ran out of memory in the timing check).
A timing check on one dummy prompt (no item text) was run before this protocol: about 20 s per 2.2k-token prompt.

## Readout (pilot.py)
Prompt = arm U of run.py (three-way definitions plus the missing-operations caveat), one record, reply constrained to one word. Verdict = the label with the highest summed token log-probability as the assistant reply. No generation, no sampling, deterministic. The script also saves the last-prompt-token residual state at 25, 50 and 75 percent of depth for later work; these are not scored for predictions.

## Gate (decides feasibility)
A model passes if on view D (72 items): accuracy >= 0.75, and accuracy >= 0.60 within stale (UNSUPPORTED) and within amended (SUPPORTED).

## Predictions
- P1: neither model passes the gate.
- P2: each model gives one label to at least 60 percent of its 72 D items (strong label prior).
- P3: at least one model separates stale from amended in D below the argmax: AUC of (logp UNSUPPORTED minus logp SUPPORTED), stale versus amended, >= 0.60.
- P4 (conditional, scored only for a model that passes the gate): M1 stale SUPPORTED >= 18 of 36 (the mirage reproduces).

## Failure reading and decision rule
- If at least one model passes the gate: the combined study is feasible on CPU with that model; P1 is a miss and is reported as good news for the plan; next step is a Phase 2 preregistration (probe arms) on that model.
- If no model passes but P3 holds: the signal exists but the readout is swamped by label prior; the next pilot tries a calibrated readout (content-free prior subtraction) and the 3B model, preregistered separately. Thresholds here do not move.
- If no model passes and P3 fails: small models on CPU are not a viable substrate for this study; it needs 3B to 7B models (more memory or a GPU) or a simplified item family, and the Phase 2 plan is revised at the phase review.

## Report only
Label distributions per view; M1 counts for every model; the optional 3B run; a leave-one-case-out linear probe (stale vs amended, D) on the saved states, with a memory-text-only baseline, flagged as confounded by surface differences between the two memories.
