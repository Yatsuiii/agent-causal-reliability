# Released replay source-availability trace

Lane: causal reliability research. Owner: research agent.
Question: how do the pinned released loader, graph, planner, setup, replay-context
builder and repaired-trace validator handle the six previously exposed snapshots
with references to absent memories?

This is a deterministic implementation diagnostic, not a new method experiment.
The source properties and code have already been inspected. No discovery,
held-out evaluation, full replay, repaired outcome, or causal efficacy is claimed.
Source revision: 713724491b9bbc6e55f0f9d8723da0eb0766ced7.

Baseline: released same-task clean records, used only in separate evaluator-side
prefix-reconstruction controls. Candidate/change: released faulty records without
repairs, aliases or inserted preimages. No actor receives clean records.

Plan and pre-execution expectations, informed by static inspection:

1. Pin the prior sealed audit, all selected inputs and imported upstream Python
   source. Select exactly the six missing-reference cases from that audit, not by
   hand-maintained task IDs. Keep combined fault labels intact.
2. Invoke original case loader and deterministic graph/provenance/affected/support/
   optimizer functions with released default policy. Expect missing non-root
   references not to reject the case: root presence is what the loader checks.
   Expect graph construction to skip absent memory endpoints, with warnings for
   empty producers rather than reconstruction of missing nodes.
3. Run original setup at the resulting plan's first replay point using a real
   ReactAgent with empty tools. Record IDs/statuses only. A missing ID at this cut
   may not yet have been produced; do not infer a historical defect from that alone.
4. Separately reduce unchanged historical prefixes before each missing-memory
   consumer with no repair dispositions. This is a diagnostic, not the planner's
   post-replay state. Expect missing IDs to remain absent in faulty reconstruction;
   compare clean reconstruction separately at matching event IDs. Build original
   replay contexts without invoking a backend and report active-memory IDs only.
5. Call the original repaired-trace validator on unchanged source records with
   identity remaps. This is a contract probe, not a repaired-result validation.
   Expect no absent-memory closure check; record any unrelated rejection rather
   than changing the input to evade it. Add explicit constructed contract controls
   for absent memory references and missing step edges, separate from source cases.
6. Record all six cases, code symbols/line numbers, results, limits and a one-command
   reproduction path in this small staging bundle. Raw corpus stays on Windows.

Gates: six selected/processed cases; all input/code pins match the revision and
prior audit; no model/embedding/network/tool calls; classifications follow actual
function returns or explicit errors; reproducible receipts. Any unmet gate blocks
the relevant conclusion. A surprising result is preserved, not reclassified away.

Unavailable SDK/YAML imports may be replaced only by fail-closed import sentinels.
Original provider functions must be blocked before importing agent modules.
No YAML loader will be called: instantiate the original config dataclasses with
their declared defaults, retaining the pinned base config for comparison.
The main CLI and live tool/model paths are outside this run's scope.

Kill/continue rule: retain CAUTION on causal use and the earlier reviewer-batch
SHELVE decision. Do not call a static path or setup diagnostic an observed full
replay failure. If source availability cannot be reconstructed without oracle
repair, historical replay claims remain unadmitted. No native/paid/model runs.
