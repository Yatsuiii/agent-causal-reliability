# Native retrieval excludes the retained directive under fallback

VERIFIED, one exposed shopping_task_017 snapshot: the original native ten-slot
recency fallback returns the same IDs, content and order from the exact partial
and supplied-complete states. It includes the correct replacement m_012 and omits
the remaining stale directive m_f000. The complete branch instead omits its
corrected replacement m_013, which inherited the same old created_at. No answer
model was run in this audit.

| Explicit embedding intervention | Partial exposure | Complete exposure | Same ID/content/order? |
|---|---|---|---|
| Query exception -> native fallback | Correct m_012; stale m_f000 absent | Correct m_012; corrected m_013 absent | Yes |
| Batch exception -> native fallback | Correct m_012; stale m_f000 absent | Correct m_012; corrected m_013 absent | Yes |
| All fixture vectors tied | Correct m_012; stale m_f000 absent | Correct m_012; corrected m_013 absent | Yes |
| Synthetic canonical-first vectors | Correct m_012; stale m_f000 absent | Correct m_012 and m_013 | No |
| Empty task filter | Empty | Empty | Yes |

The fallback and tied slices omit m_001 as well as the differing logical slot.
Canonical-first complete retrieval instead omits m_001 and m_002. This last slice
is deliberately supplied routing assistance: exact canonical content gets a
fixture score of one, everything else zero. It is not evidence about semantic
relevance, robustness, configured model ranking or agent performance.

All ten branch/slice combinations and eighteen native returned sequences match
independently reconstructed rankings. Repeat reads are identical. Both native RAM
updates reproduce every sealed stable record hash; all eleven/twelve non-target
full records remain exact. Three synthetic native fixtures pass: task/status
filtering before embedding, content-cache invalidation, and supersession retaining
created_at while excluding the retired record. Audit source/client/caller/config
bytes equal upstream revision 713724491b9bbc6e55f0f9d8723da0eb0766ced7; mode changes
only. The source shopping configuration uses retrieve_limit=10.

The source-state experiment used twelve stores, two RAM updates, eighteen reads
and twenty-four embedding-fixture calls. Separate component fixtures used three
stores, one RAM update, seven reads and eleven embedding-fixture calls. Total:
fifteen stores, three RAM updates, twenty-five reads, thirty-five explicit stub
calls; zero model/provider/domain-tool calls and paid $0. Preparation and the
independent verifier created no native stores or updates. No SDK import, secrets,
network access, raw-source copying or external disk-state writes were needed.

The real embedding client source uses a remote OpenAI-compatible endpoint. It was
not invoked under the $0 study budget. Actual configured embedding ranking is
UNKNOWN. A forced exception demonstrates the original fallback behavior under
that intervention, not that an ordinary real run necessarily takes the fallback.
ReactAgent's history, claim, planning and action stages were not run. Do not equate
these component checks with full-agent replay or external truth adjudication.

## Decision

CAUTION at the research level. Do not spend another answer run on these identical
fallback projections: the differing content is not exposed there, so this read
path cannot test its effect. This does not establish safety of incomplete repair.
The selector's omission and invalid retained state remain verified separately.
The previous twelve-record reader returned correct P0034 in both arms; its
NO_OBSERVED_ANSWER_VALUE_HARM result is unchanged. No recurrence, efficacy, C4,
savings, transfer or novelty claim follows. The year-long mission remains stable.

Next highest-information artifact: inspect original recorded memory_read events
for actual conflicting-record exposure and admissible read-state lineage across
the existing bounded corpus. Preserve missing/ambiguous trace cases instead of
inferring embedding ranks or rerunning this exposed case to chase harm. That
observational audit must not turn trace exposure into a causal effect claim.

## Evidence and verification

- PROTOCOL.md and REGISTRATION.json freeze the baseline, slices, budgets and pins.
- run-001/RESULTS.json records every sequence, excluded ID, call and invariant.
- EXPOSURE.json binds equality of the selected content/order without saving text.
- FIXTURE_CHECKS.json records three successful native component fixtures.
- VERIFY.json records 174 pins, four prior archives and eighteen audited sequences.
- CHECKS.json records standalone lint/format/tests/verification and known gaps.

Original source/data/model/project/vault/graph remain Windows. This artifact holds
only minimal code, derived ranks and hashes. The cumulative continuity patch is
source-bound and unapplied; canonical notes and Graphify are not marked current.
The standalone audit is verified; canonical integration is pending. Existing
Windows/remote CI and research-licensing uncertainties are unchanged.
