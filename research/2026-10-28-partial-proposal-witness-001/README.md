# Correct narrow readback leaves a contradictory directive active

VERIFIED in disposable native state: applying exactly the model's single selected
update produces a correct narrow readback, while the missed obsolete-choice
directive remains active and content-exact. This is an evaluation counterexample,
not a passing complete repair.

| Check | Observed |
|---|---|
| Actual model-selected record | m_f011 only; no added evaluator root |
| Native update | m_f011 superseded by m_012, P0034/user8 |
| Full serialization/reload | Exact |
| Non-target full records | 11 exact: ten non-conflicting plus one known stale directive |
| Narrow frozen reader | Correct P0034, citing m_012 |
| Missed directive m_f000 | Still active and unchanged; prefers obsolete P0024 |
| Known-conflict cleanup | Incomplete |

The writer consumed only the sealed model response, source user history and blinded
ID mapping. It used a predeclared single-field canonical form, not a general repair
algorithm. Evaluation labels entered after the update. Source author/value,
supersession, metadata cleanup and all protected full records were checked through
the original native MemoryStore API and JSON reload. Original disk state was not
changed; old target content remains retained under native supersession.

The host reference is source-inspected and exposed, not independent human semantic
adjudication. The stale preference contradicts the latest user8 choice; this does
not establish whether an alleged previous-session event really happened. The ten
unrelated records' external truth is outside the test scope.

One native MemoryStore update, two store instances, zero new model/vocabulary/
provider/embedding/domain-tool calls, paid $0. Three new binding fixtures and
lint/format pass. The 461-pin audit independently reconstructs native schema/record
hashes and the retained directive, with no additional native stores or updates.
It reproduces the narrow reader once. Actual agent recurrence remains UNASSESSED.

Decision: reject correct answer/readback as sufficient evidence of complete cleanup.
Preserve source intent3/3, failed selector coverage, and this partial native effect
as separate results. Do not add the missed record, reinterpret eleven protected
records as eleven valid facts, retry the selector, or call the witness autonomous
recovery. The year-long mission continues.

Next highest-information artifact: separately frozen fresh actor readback comparing
this exact partial state with an explicitly supplied complete-state reference.
Keep logical record IDs/order stable and vary only the unresolved directive's
content. Measure whether it changes the answer or causes abstention. Complete-state
assistance is a reference, not autonomous selection; no historical replay claim.

DDIA/APOSD review: chosen design is one source-bound canonical update in disposable
RAM with native version retention. Invariants are exact source binding, unchanged
non-target records, exclusive consumed claims and no raw-source persistence.
Rejected alternatives: deploying the known incomplete proposal, silently fixing its
missed root, or accepting narrow readback as an effect oracle. Partial failure
retains receipts; retries are refused. Smallest proof is RESULTS.json plus VERIFY.json.
This configuration is unshippable for autonomous repair because known contradictory
state remains; the bounded counterexample is reproducible.

All source data/model/project/vault/graph remain Windows. Canonical notes/map
integration is pending; a source-bound continuity patch is prepared separately.
