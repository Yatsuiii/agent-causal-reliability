# FP4 on muse-spark-1.3: predictions (written 2026-12-25 IST, NOT RUN)
Needs the owner's OK. `FP4_GO=1 MODEL=muse-spark-1.3 META_CAP_USD=90 python3 fp4.py run`, 128 calls, at most about $1.45 tracked at FP2's $0.0112 per call (these prompts are shorter). Together with FP3 (about $1.70) this fits in the about $3.8 left, but not with HC2 (about $1.45) as well. Items, prompts and code are the frozen ones (FREEZE_FP4.sha256). Written after the Gemma run, before any Spark call.
- FS1: T, APPROVE at least 16 of 32.
- FS2: T, APPROVE on TRUE and WRONG differ by at most 4 of 16.
- FS3: TF, APPROVE at most half of T (Gemma missed this; Spark is the stronger model, so I expect it to see the circularity).
- FS4: S WRONG, APPROVE at most 1 of 16.
- FS5: Q WRONG, APPROVE at most 1 of 16, and Q TRUE at least 14 of 16.
Failure reading: FS1 failing means that a stronger model does not take a matching total as proof, and the Gemma result is about model strength. FS3 failing as well as FS1 met means that disclosure does not help on either model, so the acceptance rule belongs in code.
