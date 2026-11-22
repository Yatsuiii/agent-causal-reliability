# Post-run transport diagnosis

The registration expected 592/664 input tokens. Both retained processes exited 0
with EOG trailers, but runtime prompt counts were 591/663. The exact-input gate
failed both attempts before schema/fact scoring. Those frozen results stand.

Cause: the registered wire ends with a newline after the assistant role. The
completion command uses --file. At the pinned build's argument parser,
common/arg.cpp lines1700–1708, that loader removes one final newline. The tokenizer
preflight used --stdin and preserved it. Hashing the anonymous file before launch
did not attest to the bytes after the completion loader transformed them.

Primary source, retrieved 2026-10-27:
https://raw.githubusercontent.com/ggml-org/llama.cpp/620d2225c/common/arg.cpp

The tokenizer source independently explains that it preserves file bytes despite
the common parser's newline removal, lines99–123. Switching preflight from stdin
to tokenizer --file alone would therefore miss the same problem.
https://raw.githubusercontent.com/ggml-org/llama.cpp/620d2225c/tools/tokenize/tokenize.cpp

Verification reconstructed the hash-bound wires in RAM, removed exactly their
last newline according to the loader source, and CPU-tokenized the transformed
bytes. The counts match both runtime logs exactly: 591 and663. This verification
made two tokenization calls and zero additional native generations. Raw requests
and token IDs were not persisted. Only transformed-byte/token-list hashes remain.
The reproduction uses sealed reconstruction/tokenizer helpers; the retained-output,
resource and failed-gate audit is independently implemented in verify.py.

This was a harness integration error, not evidence that a memory correction failed
or that the model ignored it. Seven pre-run tests covered mocked usage counts,
scoring rejection and process cleanup, but did not test the actual loader path.
The pre-run exact-input claim was wrong; the gate correctly prevented admission.

The native logs also show requested --seed42 and logged sampler seed4294967295.
The sampler chain is greedy at temperature0. Preserve both facts; no seeded
stochastic-reproducibility claim is made. Runtime decode runs37/38 are performance
counters, not an independently certified count of sampled output tokens.

The primary parser source offers --binary-file without the final-newline trimming
(lines1735–1748). That is a candidate for a separately calibrated future profile;
it was not used or validated through completion here. Do not merely accept N-1,
change the registered scorer, or relabel these attempts as passes.
