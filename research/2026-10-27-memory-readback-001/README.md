# Memory-only model readback: registered trial invalidated

Lane: causal reliability research. One exposed customer-support case, two fixed
local CPU completions. Registered admission: **0/2**, because the completion loader
changed each prompt after preflight. No retries or changed thresholds.

| Arm | Raw answer: status / refund days | Citations | Runtime | Registered gate |
| --- | --- | --- | --- | --- |
| Original memory | processing /57 | m_f003,m_f002 |19.79s |FAIL:592 expected,591 runtime prompt tokens |
| Corrected memory | delivered /30 | m_011,m_010 |21.49s |FAIL:664 expected,663 runtime prompt tokens |

**POST-HOC EXPLORATORY ONLY:** both raw objects match the output shape, cite the
visible supporting records, and follow the displayed memory on both scoped fields.
The original object's source-truth matches are0/2 and the corrected object's are2/2.
These observations are not admitted experimental passes. The supplied correction
was selected/routed by the reference procedure; the model did not diagnose or repair.
IDs/content/order changed together. This is not evidence of autonomous recovery,
full historical replay, novelty, general reliability, or savings.

Both processes exited0 with EOG, within60 seconds and the sampled5GiB RSS cap;
combined run including post-asset hashing42.70 seconds, below180 seconds. Peak RSS
was4,947,591,168 /4,950,093,824 bytes. Minimum observed system MemAvailable was
6,077,775,872 /5,700,829,184 bytes. These are sampled resource measurements, not
continuous worst-case guarantees. Both owned children were reaped. Two model loads,
zero additional generations, no paid/provider/embedding/tool calls. Model weights,
raw source packets and native snapshots remain on Windows.

Diagnosis: --file removes one trailing newline. The preflight tokenizer preserves
it. See COUNTER_TRACE.md and the pinned upstream sources there. Post-run transformed
input tokenization matches both runtime counters; this does not retroactively fix
the actual input. Frozen code/protocol/registration/raw outputs/results are retained.

Verification: seven pre-run fixture tests passed (TESTS.txt). Independent retained
output/resource audit plus source/model/runtime hash checks and transformed-input
tokenization passed (VERIFICATION.json):101 source files,43 runtime assets. Ruff
passed for readback.py,test_readback.py,verify.py. The verifier never executes
readback.main or generates responses:

```bash
PYTHONDONTWRITEBYTECODE=1 /home/Yatsuiii/.local/share/uv/python/cpython-3.12.13-linux-x86_64-gnu/bin/python3.12 -B verify.py
```

This command rechecks source assets, reconstructs in RAM and performs two CPU
tokenizations; it writes no raw requests. Do not rerun readback.py execute: its
exclusive claim is consumed. MANIFEST.json covers retained files; the sibling ZIP
and SHA256 receipt preserve a compact transportable bundle.

Verdict: **SHELVE this registered CPU transport profile** under its precommitted
failure rule. **CAUTION** on the broader readback claim. The earlier reviewer-batch
SHELVE remains in force. The next action is byte-preserving transport calibration
before any new research completion; see NEXT.md. Canonical project integration
remains pending; no Windows project or earlier bundle was changed.
