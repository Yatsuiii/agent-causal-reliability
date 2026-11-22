# Byte-preserving completion loader verified

Lane: causal reliability research. Verdict: **valid transport calibration** for
this pinned local CPU runtime. This is synthetic infrastructure evidence.

The actual completion program with --binary-file and --no-escape preserved exact
loaded prompt bytes and every token ID in4/4 predeclared cases. --file reproduced
the final-newline defect in3/3 newline cases; its no-newline control passed.
Each mismatch was rejected by the exact-input gate. No offset was accepted.

| Public sentinel | --file exact bytes/IDs | --binary-file exact bytes/IDs | Token counts: file /binary |
| --- | --- | --- | --- |
| Canonical template with final LF | FAIL | PASS |16 /17 |
| Same wire without final LF | PASS | PASS |16 /16 |
| Literal backslashes, quotes, Unicode | FAIL | PASS |31 /32 |
| Embedded role delimiters | FAIL | PASS |20 /21 |

The sentinels were independently rendered using the pinned Jinja2 template and
compared with explicit framing before dispatch. The no-LF control intentionally
removes the rendered template's last byte. Independent vocabulary-only stdin
tokenization supplied expected IDs. Completion --verbose-prompt supplied the actual
loaded bytes and token list; this tests the completion loader itself. The role
sentinel checks byte preservation, not prompt-injection resistance.

All8 fresh completion invocations used -n0 and no warmup/conversation. Their sampler
counters were0, stdout whitespace only, and exits0. Each owned child was stopped.
Dispatch and post-pin verification took19.84s; each child took2.24–2.35s. Maximum
sampled RSS4,933,984,256bytes; minimum sampled MemAvailable5,830,303,744bytes. All
met the predeclared60s/cell,180s total,5GiB RSS and1GiB headroom limits. Anonymous
input FDs carried write/grow/shrink/seal locks and matched pre/post hashes.

Cost:8 native completion-program/model initializations,6 vocabulary-only
tokenizations,**0 generated responses**,0 paid/provider/embedding/tool calls.
Model weights remain on Windows; only public sentinels, logs and receipts are here.

Checks: native matrix8/8 expected behaviors; exact-input gate passes4/4 candidate
and rejects3/3 corrupted baseline wires; independent verify.py checks100 pinned
files, raw bytes/IDs, argv, resource samples, sealed-input receipts and0 sampling.
The original frozen failed trial is byte-identical. calibrate.py verify separately
rechecks the saved cells. Ruff lint/format pass. No repository code was changed;
the broad repository test suite was not rerun for this standalone calibration.

```bash
PYTHONDONTWRITEBYTECODE=1 /home/Yatsuiii/.local/share/uv/python/cpython-3.12.13-linux-x86_64-gnu/bin/python3.12 -B verify.py
```

The verifier imports no native helper and performs no inference or tokenization.
Its checks use retained logs and pin files. MANIFEST.json plus the sibling ZIP
and SHA256 receipt preserve the bundle. The single-use run claim stays consumed.

Boundaries: -n0 proves loading/tokenization; it does not evaluate a prompt or
decode a response. The runtime performance printer shows minimum1 context tokens/
runs even here, so those counters must not be used as proof of sampling. Actual
sampler logs report0. Seed42 is requested; greedy selection executes no sampling.
No Windows execution, GPU profile, model quality or new research result is certified.

Decision: use --binary-file in a separately versioned future profile with exact
per-request pre-dispatch attestation. The old trial and reviewer-batch failures
remain failed/shelved. Next: integrate the byte/token gate into the new request
path before reserving any response; register a distinct case with exposure status
and a deterministic extraction baseline. That research execution has not occurred.

Source rationale:
[Pinned parser](https://raw.githubusercontent.com/ggml-org/llama.cpp/620d2225c/common/arg.cpp)
and [completion program](https://raw.githubusercontent.com/ggml-org/llama.cpp/620d2225c/tools/completion/completion.cpp).
The empirical table above comes from the retained local processes, not the source
inspection alone. Before registration, this Python build lacked named file-seal
constants; Linux UAPI values were checked against installed headers and used.
No native calibration invocation had occurred before that preparation fix.
