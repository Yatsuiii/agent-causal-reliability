# Completion input transport calibration

Lane: causal reliability research. Artifact: executable calibration and retained
byte/token attestations. Owner: research agent. Synthetic infrastructure check only.

Plan: freeze public sentinels and exact model/runtime/helper identities; run the
actual completion loader with zero generation; independently audit every retained
prompt/token log and resource receipt; preserve a report and archive.

Hypothesis: --binary-file with --no-escape preserves the complete UTF-8 prompt and
token sequence, including the terminal template newline. Baseline: current --file
with all other arguments identical. Expected defect: removes exactly one final LF.
Do not treat this known-defective baseline as a research-method comparison.

Four predeclared cases: canonical newline, same wire without terminal newline,
literal backslash/quote/Unicode payload, embedded role delimiter payload. Jinja2
independently renders the pinned model template; explicit host framing must match.
The no-newline case deliberately removes only that final byte after rendering.
Public sentinels and token IDs may be retained; no research packets are loaded.

For each case: --file then --binary-file, fresh CPU process, same pinned Qwen3-4B
Instruct2507 Q4_K_M and llama.cpp b11669/620d2225c. Existing resource/sampling flags
from the prior frozen command, plus --verbose-prompt and unprefixed/untimestamped
logs. Set -n0, no warmup, no conversation; do not enter the generation loop.
The completion program's verbose log exposes its own loaded prompt and token IDs
before the loop. Compare exact bytes and every token ID with independent stdin
tokenization. Performance counters are not used as input-length attestations.

Acceptance gates:
1. All4 binary-file cells preserve exact bytes and exact IDs; runtime/argv/greedy
   sampling identity matches registration. Missing evidence or mismatch rejects.
2. All4 file cells match the frozen loader transformation, including exact no-LF
   control. The3 LF cells must be rejected by the exact-input gate.
3. All8 zero-generation processes exit0, stdout whitespace only, n_predict0,
   greedy sampler, no EOG response. All children stopped within60s/cell and180s
   whole dispatch; sampled RSS<5GiB and MemAvailable>=1GiB. Input FDs write-sealed.
4. Original failed trial, pinned helpers/runtime/model/template remain unchanged;
   report includes all cells and native model loads separately from0 responses.

Budget: at most8 completion program invocations,0 sampled/generated responses,
6 expected distinct vocabulary-only tokenizations (the no-LF control shares one
wire with the transformed canonical case). No retries, paid/provider,
embedding/tool/network operations. Model weights stay on Windows. A malformed log,
resource failure, or candidate mismatch is retained and kills this profile; never
change thresholds after outcomes. Single-use claim, exclusive evidence files.

Source inspected before calibration:
https://raw.githubusercontent.com/ggml-org/llama.cpp/620d2225c/common/arg.cpp
--file removes final LF at1700–1708; --binary-file preserves it at1735–1748.
https://raw.githubusercontent.com/ggml-org/llama.cpp/620d2225c/tools/completion/completion.cpp
Verbose loaded prompt/token IDs at345–349; noninteractive n_predict0 skips the
decoder loop at495. This validates loading/tokenization, not prefill/decode or a
research answer. Earlier trial remains failed; held-out readback remains untested.
