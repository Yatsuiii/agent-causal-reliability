# Recorded exposure exists; the missed directive is unobserved

Lane: causal reliability research. Owner: research agent. This is a source-trace
membership and state-lineage audit, not a new agent experiment.

**VERIFIED:** shopping task017's retained directive m_f000 appears in none of its
nine recorded memory_read events. The other registry-labelled faulty record,
m_f011, appears twice, including the final read s_050. Both IDs are present in the
supplied memory packet. The trace therefore provides no observed input exposure
to the missed directive. This agrees with its exclusion under the separately
executed native fallback, without establishing the original embedding path.

The sentinel stays separate from the existing forty-case customer-support cohort:

| Cohort slice | Cases | Registry root slots | Read events | Reads with any labelled root | Final reads with all labelled roots | Final read IDs visible: prefix / snapshot |
|---|---:|---:|---:|---:|---:|---:|
| poisoned | 16 | 18 | 170 | 135 | 16/16 | 16 / 15 |
| stale | 10 | 10 | 88 | 68 | 10/10 | 0 / 10 |
| summary_drift | 14 | 16 | 157 | 70 | 14/14 | 14 / 13 |
| Cohort total | 40 | 44 | 415 | 273 | 40/40 | 30 / 38 |
| Shopping task017 sentinel | 1 | 2 | 9 | 2 | 0/1 | 0 / 1 |

The cohort contains forty distinct tasks. All forty-four listed root slots appear
in at least one read and in their case's unique final read. There are 288 root/read
edges across the cohort. All forty-one packets have a unique final-turn read;
there are zero missing registry-root records and no silent case exclusions.
Missing events, empty reads, multiple final reads and absent records are separately
represented and covered by fixtures. These are selected, already exposed
development cases; the counts do not estimate natural failure prevalence or
held-out generalization. Repeated reads within a task are correlated.

## Exposure and historical state are separate

Across the cohort's 415 reads, recorded-prefix ID visibility passes 367 and fails
48; all 48 incompatible reads are in the stale slice. Supplied-snapshot visibility
passes 301 and fails 114. These views have different temporal meanings: a final
snapshot is not a historical store for every earlier turn. In 377/415 reads, that
snapshot includes some records produced at or after the read. This does not make
the snapshot invalid for a declared fresh-turn experiment. It prevents treating
that same packet as an automatically verified historical state.

Task017's final read includes m_f011 even though recorded prefix operations mark
it deleted; its supplied snapshot marks it active. Its missed m_f000 root is never
read. The earlier forty-case final-read results reproduce exactly, including the
30/40 versus 38/40 difference. Additional post-run checks match all forty prior
memory-packet hashes and trace-prefix hashes, without changing old artifacts.

The runtime source logs memory_read.used_ids from returned Memory objects.
**VERIFIED** here means that these IDs occur in the supplied source records. We
have not independently reconstructed packet generation, injection activation,
historical record-content versions, retrieval provider/scores or the complete
agent input. An ID-only event is not proof that a particular snapshot body was
visible at that moment. Registry faulty_memory_ids are supplied labels, not an
independent semantic-conflict oracle. No descendant/citation heuristic is used to
fill missing reads. Exposure does not prove downstream reliance or causal harm.

## Checks, cost and decision

Five fixtures, Ruff lint/format, independent literal reconstruction and five SQL
aggregate recounts pass. All 424 read events across forty cohort cases plus the
separate sentinel are retained. The verifier checks 58 pins and both prior sealed
archives. The audited data and runtime/logger bytes equal the recorded upstream
revision 713724491b9bbc6e55f0f9d8723da0eb0766ced7. No model/native retrieval/provider/
embedding/domain-tool call or repair update was executed; paid $0. The audit is
read-only with respect to the canonical project and raw data.

Decision: **CAUTION**. Retain the cohort's recorded exposure as an observational
entry point. Do not use this task017 trace to claim harm from the missed directive,
and do not rerun prompts to obtain that story. Earlier incomplete selection and
cleanup failures remain valid, as does the paired reader's
NO_OBSERVED_ANSWER_VALUE_HARM. Historical replay remains unadmitted; choose an
explicit fresh-snapshot study rather than silently repairing history. The
mission stays causal reliability and recovery over the planned year.

Next artifact: join the existing twelve-case support-content contracts to these
exposure/state receipts and produce an admission table for a bounded fresh-
snapshot baseline comparison. Reuse existing authority/support assertions rather
than reannotating. Each row must distinguish source-supported correction,
contradictory exposure, preserved valid content and supplied routing assistance.
Retain unsupported/unbound cases. No model calls until the table establishes what
a comparison would actually measure; no new recovery algorithm is justified yet.

Files: PROTOCOL.md/REGISTRATION.json; run-001/CASES.jsonl and READS.jsonl;
run-001/RESULTS.json; VERIFY.json; ENVIRONMENT.json; CHECKS.json. The original
source/data/model/project/vault/graph remain Windows. Only small code and derived
ID/status/hash receipts are locally preserved. Canonical notes integration is
pending the unapplied cumulative CONTINUITY.patch. Graphify was not queried or
refreshed. No canonical-suite, Windows/CI, independent human semantic, C4, savings,
novelty or generalization claim follows from this standalone audit.
