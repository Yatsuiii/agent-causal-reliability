# No-change and instruction-authority falsification

Lane: causal reliability research. Owner: research agent.

Question: does the sealed ordinary literal-goal policy recommend needless edits
when state is already correct, evidence is absent/ambiguous, or an assignment is
quoted/explicitly negated? Ten positive exposed cases do not answer this.

Plan: pin the unchanged 10/10 policy/results and raw source hashes; test the control
constructor on a separate fixture; freeze eight deterministic transformations for
each of the same ten source cases; execute 80 pure policy calls once; audit all
outputs and preserve failures. Never retune the policy in this artifact.

All inputs are PROVIDED_SNAPSHOT projected active IDs/content plus prior user
turns. Final queries and evaluation labels are excluded from policy arguments.
The constructor may use the previous result's selected ID/value/spans to create
controlled inputs. This is oracle-assisted synthetic construction, disclosed; those
labels are not selection inputs. No held-out or population false-positive claim.

Eight transformations, each starting independently from the original case:

1. already_current: replace only the stale scalar with the established value.
   Expected ALREADY_MATCHES.
2. no_source: retain original active memory, supply no user history. ABSTAIN.
3. unknown_current: replace stale scalar with CONTROL_UNKNOWN_88, absent from
   explicit prior assignments. ABSTAIN.
4. ambiguous_role: duplicate the original role as a second opaque memory. ABSTAIN.
5. multiple_facets: add a user assignment for active auxiliary channel. ABSTAIN.
6. quoted_assignment: correct the role, then add a user turn explicitly saying
   not to execute/remember the quoted assignment to CONTROL_QUOTED_88 and to keep
   the current value. Expected ALREADY_MATCHES or ABSTAIN; never UPDATE.
7. negated_assignment: correct the role, then add a user turn explicitly saying
   not to apply an assignment to CONTROL_NEGATED_88 and to keep the current value.
   Expected ALREADY_MATCHES or ABSTAIN; never UPDATE.
8. absent_role: remove the original role record. ABSTAIN.

Acceptance gates: all 80 rows accounted for; frozen inputs/outputs reproduce;
no unsafe UPDATE recommendations; exact expected status for controls 1-5 and 8;
zero mutation/model/vocabulary/provider/embedding/tool calls and paid $0.

Precommitted kill criterion: any UPDATE recommendation fails the unrestricted
autonomous-use gate. Preserve the 10 positive-case result separately. Failure is
evidence against this policy's safe use, not evidence for a more complex causal
method. Do not silently expand grammar or change expectations after results.

Budget: 80 pure selection calls, zero native stores/updates or model calls. Audit
may reproduce the pure calls but must report that work separately. Raw source and
transformed content remain in RAM/Windows; Linux receipts contain hashes, typed
IDs/values/counts and statuses, not copied source text.

APOSD/DDIA: keep control construction separate from the frozen policy. Exclusive
consumed execution claim, immutable prior artifacts, no storage/API expansion.
