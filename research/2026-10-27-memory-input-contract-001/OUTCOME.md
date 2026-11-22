# Outcome ledger

Decision: keep trace-memory reference closure separate from historical replay admission.
Lane: causal reliability research. Owner: research agent.
Status: verified standalone contract/checker; integration into the shared CLI pending.
Evidence label: VERIFIED for engineering conformance; UNKNOWN for historical replay,
semantic correctness, research novelty, recovery quality and token savings.
Artifact: /home/Yatsuiii/.plans/research-preservation/2026-10-27-memory-input-contract-001

Precommitted gates: 17 meaningful conformance tests; frozen contract/code/data;
all 150 faulty and 150 clean packets; all six known faulty rejections/35 use and
four invalidation occurrences; all 150 clean packets closed; no oracle/clean input
to the checker; independent recount/reproduction. All pass.

Result: 150/150 clean closed; 144/150 faulty closed and six unresolved-reference
rejections, zero malformed source packets. SQLite packet-scoped LEFT JOIN agrees
on every occurrence and all slices. See run-001 and INDEPENDENT_VALIDATION.json.

Decision: use ordinary referential integrity as an ingress check before graph
construction, never as a new diagnosis mechanism. Unresolved or malformed input
must stop; closed input only advances to other checks. No oracle repair or dropped
denominators. Earlier local reviewer batch stays SHELVE.

Kill condition: any missed known rejection, rejected clean conformance packet,
metadata-dependent decision, source mutation or unreproduced result blocks this
contract's validation. A closure pass cannot waive historical-state evidence.

Next action: owner research agent takes one source-closed case and documents the
admissible actor-visible cutoff state and remaining reconstruction uncertainty.
Do not keep polishing this guard or launch a method batch from its pass counts.

Canonical integration remains pending under this session's filesystem boundary.
Keep raw data/project on Windows; this small staged receipt is the durable record.
