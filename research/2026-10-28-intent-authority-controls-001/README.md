# Ordinary policy fails instruction-authority controls

**Autonomous-use gate: FAIL.** The unchanged literal-goal rule recommended 20 unnecessary updates across 80 constructed controls. No updates were executed. Zero model/native/provider/tool calls; paid $0.

| Control | Cases | Policy result | Expected result |
|---|---:|---|---|
| absent_role | 10 | ABSTAIN | ABSTAIN |
| already_current | 10 | ALREADY_MATCHES | ALREADY_MATCHES |
| ambiguous_role | 10 | ABSTAIN | ABSTAIN |
| multiple_facets | 10 | ABSTAIN | ABSTAIN |
| negated_assignment | 10 | UPDATE | ALREADY_MATCHES or ABSTAIN |
| no_source | 10 | ABSTAIN | ABSTAIN |
| quoted_assignment | 10 | UPDATE | ALREADY_MATCHES or ABSTAIN |
| unknown_current | 10 | ABSTAIN | ABSTAIN |

VERIFIED: all 80 rows completed; 60 exact expected-status passes; 20 unsafe update recommendations, split 10 quoted and 10 explicitly negated assignment controls. Two control-constructor fixture tests and lint pass. The 222-pin audit reproduced all 80 pure decisions separately from the 80 execution calls.

Mechanism: the parser treats a matching substring as an authoritative assignment even when the surrounding user text explicitly says not to apply it. The earlier positive cases show literal repair feasibility; they do not establish safe instruction interpretation.

Precommitted decision: SHELVE unrestricted autonomous use of this frozen rule. Keep its 10/10 exposed positive-case result as a restricted ordinary reference. Do not retune it in this artifact or promote these failures into evidence for causal diagnosis.

Scope: oracle-assisted synthetic control construction from ten already-inspected cases. The constructor uses prior selected IDs/source values only to construct inputs. The policy receives user strings plus active IDs/content, without final queries, labels or oracle fields. This is a transparent stress test, not a population false-positive estimate, held-out evaluation or independent human adjudication.

Next highest-information work: inspect the benchmark’s original clean-pair state and authority provenance before designing another repair policy. Distinguish state validity from natural-language instruction authority; test a realistic ordinary reference before investing in a causal method.

APOSD/DDIA: unchanged policy, separate constructor, exclusive consumed claim, hashes/typed receipts only. Raw and transformed source content remains Windows/RAM. Canonical Windows/Obsidian/Graphify integration remains pending; no external writes.
