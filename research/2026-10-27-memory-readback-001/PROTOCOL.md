# Matched memory-only readback: CPU CLI profile

Lane: causal reliability research. Owner: research agent.
Status: planned, pre-generation. One already exposed customer_support_task_002.

Question: does the same fixed model read the two scoped facts differently from
the original versus ordinarily corrected native store? This tests use of a supplied
correction, not autonomous diagnosis, source selection, repair quality or C4.

The prior NEXT_READBACK card proposed two responses, 512 output tokens and 60 seconds
per response, 180 seconds total owned-runtime wall time. Keep those limits.
Current preflight found no GPU device nodes/NVIDIA access and socket creation denied.
No GPU/server completion was attempted. Choose an explicit new CPU CLI transport:
same pinned Qwen3-4B-Instruct-2507 Q4_K_M model, llama.cpp b11669/620d2225c,
device none, zero GPU layers, two CPU threads, context4096, batch64/ubatch32,
f16 KV, flash-attention off, no warmup, no conversation wrapper, no context shift,
no prompt/session cache, offline. Fresh process per arm. This is not a reproduction
of the old GPU reviewer profile and does not reopen its shelved batch.

Inputs: reconstruct the exact previously verified nine-record state before s_046.
The corrected arm applies the previously verified source-copy operation and native
serialization/reload. Render active IDs/content sorted by ID, with identical
instructions and the final memory-only user request. No trace, source observations,
root list, fault labels, trust/oracle metadata, clean data or expected answer in
the answer prompt. Correction changes IDs/content/order together; do not isolate
one of those as the cause. Known root/routing assistance belongs to the fixed
reference repair, not the model answer policy.

Output contract: exactly order_status (string/null), refund_window_days(integer/null)
and evidence_memory_ids(unique list of displayed IDs). No explanations or extra keys.
If absent/conflicting, abstain with null. No output grammar, retries, feedback,
post-generation correction, seed search or second sample. Order original then
corrected. Temperature0,seed42,top_k0,top_p1,min_p0,repeat_penalty1,repeat_last_n0.

Evaluator probes: source-backed order status and refund days from the two retained
paired observations, plus displayed-memory faithfulness. Score fields, abstentions,
schema/extra keys, citation identity and scoped supporting IDs separately. This is
two-field scoring, not full semantic precision or independent human adjudication.
Original memory displays processing/57; corrected displays delivered/30. These
are evaluator expectations already exposed before this trial, never prompt constants.

Admission gates: verify prior manifests and exact source/model/runtime/dependency
hashes; independently render the pinned model template with Jinja2 and compare
explicit role framing; CPU tokenizer must show the exact host-owned token prefix/
suffix with literal payload unchanged; input+512 must fit4096 with4-token margin.
Use a RAM-only anonymous prompt FD, record its bytes/hash and process arguments,
never copy raw requests or model weights to Linux. Only response/log/hash receipts
are persisted. Bind code/protocol/input/token/template/sampling/resource identities
in REGISTRATION.json before consuming the exclusive claim.

Runtime guards: each owned process is limited to60 seconds including load/prefill/
decode; the two-arm wall deadline is180 seconds. Maximum RSS5GiB and minimum system
MemAvailable1GiB, sampled about100ms. No GPU guard is claimed for CPU profile.
Terminate only the owned Popen child; force-kill after2seconds grace if needed.
Host-memory/global failures stop remaining work; an isolated arm timeout is retained
and the other arm may use its single slot while the global budget remains.

EOS evidence: pinned upstream completion source prints its end-of-text trailer
only on an EOG token in noninteractive mode. Preserve stdout/stderr exactly;
remove only this declared CLI transport trailer when extracting model content.
Require trailer, process exit0, no timeout/resource failure, expected prefill usage
and output within512. Token-limit exit without EOS is failure. No JSON repairs.
Source: https://raw.githubusercontent.com/ggml-org/llama.cpp/620d2225c/tools/completion/completion.cpp

Require original/current source immutability, resource and owned-cleanup receipts.
Preserve both planned arms and raw partial outputs even on failure. Corrected-arm
failure shelves this tested readback configuration; do not extend budget/reformat
to chase a pass. A success supports only scoped model readback from corrected state
on this one exposed case. No token savings, general recovery or new-method claim.

Budget: two native completions maximum, zero paid/provider/embedding/tool calls.
CPU tokenization and source reconstruction are preparation/verification, not model
responses. Raw data and weights stay on Windows; no project or prior artifact edits.
Earlier reviewer-batch SHELVE remains unchanged. No external publication/contact.
