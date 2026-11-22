# Per-request input gate integrated and checked

Lane: causal reliability research. Artifact: request_gate.py plus lifecycle tests,
a frozen native public-sentinel probe and a next-study card. This closes the
per-request input/claim boundary; the two-arm study adapter is still pending.

run_request owns a single sealed RAM prompt. It verifies registered bytes/IDs,
command, context/budget and executed dependency pins, then invokes the actual
completion loader with -n0. Loaded bytes/IDs, zero sampling, resources and input
seals must pass. It rechecks pins before creating the response claim. Generate mode
fsyncs an exclusive response claim before launching the same binary-file path on
the same sealed FD. Its nonverbose generation logs and partial output are retained.
Probe mode cannot issue a reusable permit or consume a response slot. A registered
output directory cannot be redirected/reused. Reservations0 reject generate mode.

| Check | Result | Evidence |
| --- | --- | --- |
| Native integrated loader/input | PASS: exact bytes and17/17 IDs | native-probe-001/GATE.json; PUBLIC_PROBE_STDERR.raw |
| Native sampling/response claim | PASS:0 sampling; no response claim | Native log; native-probe-001/RESULT.json |
| Failure/lifecycle contracts |12 tests PASS | TESTS.txt |
| Independent retained-log audit | PASS;148 pins match | VERIFICATION.json; verify.py |
| Ruff lint/format | PASS | CHECKS.json |
| Actual new research generation | NOT EXECUTED | No response reserved |

Tests include the actual prior --file newline-loss log rejecting before any claim;
missing/wrong token/sampling evidence; changed pins after preflight; input/budget/
reservation failures; no repeated or redirected response; conservative consumption
on claim-fsync failure; partial-generation output retention; RAM-only prompt logs;
same write-sealed input through both stages. A real SIGTERM-resistant fixture forces
owned-child cleanup while another child stays alive; another exercises RSS failure.
Generation sequencing/usage/EOG tests use fixtures, not model answers. Final12 tests
pass after the final code changes; development reruns spent no model calls.

One native model initialization, **0 generated responses**,0 paid/provider/embedding/
tool calls; no new vocabulary tokenization. The public native probe took2.773s,
peak sampled RSS4,934,254,592bytes and minimum observed MemAvailable5,698,904,064bytes.
The child exited0 and was reaped without force. Sampling was0; performance-counter
minimum1 context tokens/runs are not interpreted as generated tokens.

The module stores only preflight hashes/counts/resources. For independent audit,
the validation wrapper separately retained the public sentinel's unmodified capture;
it permits exactly one -n0 invocation and delegates to the real capture function.
No research input was loaded. Model weights and source remain on Windows.

An initial preparation rejected the changed /usr/bin/python3.14 binary before a
plan or native claim existed. The rejection, original code and test log are under
archive/preparation-001. Only that historical renderer binary differed in the old
pin sweep; runtime/model assets and old evidence matched. This integration consumes
the already rendered pinned sentinel, so the unused renderer/Jinja2 files are
historical provenance rather than live execution dependencies. The current
supported Python3.12 interpreter and actual dependencies are pinned. Old calibration
and failed-trial files were not edited; their old live-renderer verification will
now reject that changed binary. This is not a retroactive revalidation of it.

Run the independent receipt audit without inference/tokenization:

```bash
PYTHONDONTWRITEBYTECODE=1 /home/Yatsuiii/.local/share/uv/python/cpython-3.12.13-linux-x86_64-gnu/bin/python3.12 -B verify.py
```

PLAN.json and PROBE_CLAIM.json are frozen/consumed. Do not rerun integration_probe.py
run. MANIFEST.json and the sibling ZIP/SHA256 preserve this artifact. No repository
source change or broad repository check was performed; this standalone boundary
was tested directly. Canonical Windows project/Obsidian/Graphify integration remains
pending under the current filesystem boundary.

APOSD: one public request operation owns the lifecycle; it deliberately reuses pinned
sealed evidence helpers. This provenance coupling is an explicit local-artifact
tradeoff, not a portable package API. DDIA: conservative single-host consumption;
create-exclusive and file/directory fsync before response dispatch. Process failure
and fsync-error paths are tested. No exactly-once external effects, power-loss
durability or protection from malicious concurrent binary replacement is claimed.

Known gaps: no native prefill/decode/new answer; no parent two-arm registration,
budget controller or generalized source-case constructor yet. The per-request
deadline begins after its initial dependency check; the next parent controller
must include all binding/gate/answer/postcheck time in the total180s budget.
The current zero-generation result cannot certify that whole-study deadline.

Next highest-information work is the finite distinct-case study in NEXT_STUDY.md:
freeze exposure-aware selection and ordinary source correction, add the deterministic
extraction/abstention baseline, wire/test parent budget/claims, then register at most
two responses. Further generic harness polish would not test the research claim.
The prior trial stays failed and its raw answers exploratory; reviewer-batch SHELVE
and unknown recovery/C4/generalization/savings claims remain unchanged.
