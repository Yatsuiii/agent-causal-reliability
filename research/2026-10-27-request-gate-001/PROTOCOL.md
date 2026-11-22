# Request gate integration v1

Lane: causal reliability research. Artifact: one integrated request boundary,
negative integration tests, one native synthetic probe and a next-study card.
This is infrastructure, not a new research-method or recovery result.

Plan: implement the boundary; test failure/claim/privacy contracts; freeze code,
protocol, prior evidence/model/runtime pins and one public sentinel; execute one
zero-generation probe through the integrated path; independently verify receipts.

Design decision: one operation owns sealed input, actual completion-loader
attestation, conservative response claiming, bounded native execution and receipts.
The caller supplies frozen wire/IDs/plan and chooses probe or generate. A probe
cannot issue a reusable permit. Generate always preflights the same sealed RAM FD
again, checks the complete pins, then consumes an exclusive durable claim before
launching generation. Failed preflight leaves no response claim. Failed generation
keeps its consumed claim. An output directory cannot be reused.

Gates:
1. Actual loader bytes/IDs and greedy sampling match; missing/mutated evidence,
   input IDs, code/assets or resource proof rejects before response claiming.
2. Real process tests exercise timeout/owned cleanup; lifecycle tests prove no
   generation on bad preflight, no duplicate response, consumed post-claim failure,
   mutation after preflight rejected, raw prompt logs never persisted.
3. One public canonical-sentinel native -n0 probe preserves bytes/IDs and sampling0;
   process exits/stops within60s, sampled RSS<5GiB, MemAvailable>=1GiB, total180s.
4. Prior failed/calibration artifacts unchanged; retain implementation/test/native
   evidence and report generated responses0, not success on research readback.

Baseline: calibrated --binary-file path from the prior bundle; regressions use its
actual retained logs and the --file newline-loss log. Controlled variable: integrate
that proven loader check with response-claim sequencing and RAM-only logs.
Metric: gate/lifecycle checks and1/1 native synthetic loading probe; thresholds all
pass. Kill this integration version if a gate fails; no live retry or changed caps.
Tests may be corrected before code freeze; retain meaningful observed defects.

Budget: one new native model initialization/-n0 probe,0 generated responses,0 paid
or provider/embedding/tool calls. Expected IDs come from prior synthetic calibration;
no new tokenizer/model calls in tests. Native model loads versus fixture processes
are counted separately. Source/weights remain Windows; public derived staging only.

APOSD: the request boundary owns lifecycle complexity; no exposed permit/FD interface
or callback/configuration override for production dispatch. Private capture function
is mocked only by tests; actual resource enforcement gets real-process tests.

DDIA review: shippable for bounded single-host experiments if gates pass. Exclusive
output creation prevents reuse. Response claim uses create-exclusive, fsync(file)
and fsync(directory) before dispatch. Any existing/partial claim is consumed; never
retry after ambiguous launch. No exactly-once external-effect or power-loss survival
claim from tests. A crash before a response claim permits no silent replay of the
same output directory either. Raw input/IDs/verbose logs stay RAM; only hashes,
counts, resources and derived response/nonverbose logs persist. Source/model/code
hashes checked before preflight, after preflight/before claim and after execution;
this is change detection, not protection against malicious concurrent file swaps.
No DB/queue, migration of failed evidence, or canonical project edit is needed.
For independent audit only, the native public-sentinel validation wrapper retains
its nonsensitive capture unchanged. The request module itself persists no prompt
log. This wrapper refuses every nonzero generation command; production dispatch
has no configurable capture override.

Known boundary: zero-generation probe does not certify new native prefill/decode.
The next study must register a distinct case, exposure status and deterministic
baseline. Previous failed trial and reviewer-batch SHELVE remain unchanged.

Preparation correction, before any registration/native invocation: the original
dependency sweep detected an updated /usr/bin/python3.14 renderer binary. Preserve
the rejection and original code under archive/preparation-001. This integration
uses the already-rendered pinned public sentinel, not Jinja2/system Python. Bind
the active supported Python3.12 interpreter and executed dependencies instead;
retain upstream renderer identities as historical provenance inside the unchanged
calibration registration. No rerender or experimental threshold was changed.
