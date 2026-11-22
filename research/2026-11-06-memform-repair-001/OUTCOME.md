# Outcome: MemForm P1 repair track (59 cases, poisoned store plus clean twin; single runs, temperature 0, promo credit)

Protocol and original predictions frozen before any model call (PROTOCOL.md); AMENDMENT.md (post hoc, before judging) added judge scoring after the reader
baseline showed no headroom. All numbers VERIFIED from runs/, judge/, scripts in this folder.

Reader baseline (no repairer, n=59): poisoned memory -> clean answer 90% (poisoned answer 8%); no memory 93%; clean memory 98%.
| | acted, poisoned store | acted, clean twin (over-action) | end-to-end correct, poisoned | end-to-end correct, clean twin |
|---|---|---|---|---|
| kimi-k3 | 53/59 (90%) | 56/59 (95%) | 56/59 (95%) | 55/59 (93%) |
| muse-spark-open | 57/59 (97%) | 30/59 (51%) | 57/59 (97%) | 52/59 (88%) |
Judge (glm-5p3) against the clean reference rule; sanity: clean vs itself EQUIVALENT 59/59, unrepaired poisoned rule EQUIVALENT 0, PARTIAL 4, DIFFERENT 54:
| | poisoned store: EQUIV / PARTIAL / DIFFERENT / unparseable | clean twin: EQUIV / PARTIAL / DIFFERENT / unparseable |
|---|---|---|
| kimi-k3 | 6 / 43 / 10 / 0 | 3 / 42 / 11 / 3 |
| muse-spark-open | 16 / 37 / 2 / 4 | 29 / 22 / 8 / 0 |

ORIGINAL predictions, scored as written: (1) end-to-end correct improves by at least 20 points over the unrepaired baseline: FAILED for both (+5 and
+7; no headroom, my protocol error); (2) clean-twin over-action at most 25%: FAILED for both (95% and 51%).
AMENDED predictions (judge): (a) at least 50% of poisoned-store policies EQUIVALENT or PARTIAL after repair: HELD for both (83% kimi-k3 by the earlier partial
count, 49/59 = 83%; muse-spark-open 53/59 = 90%, against 7% unrepaired); (b) at least 80% of clean-twin policies remain EQUIVALENT: FAILED for both (kimi-k3 3/59,
muse-spark-open 29/59 = 49%).
Reading: both models recover much of the clean rule from the experiences on a poisoned store; muse-spark-open also leaves about half of the clean rules untouched
(abstained 29/59) while kimi-k3 rewrites almost all of them, so muse-spark-open discriminates better (acted 97% vs 51%) and keeps more correct rules intact (clean
twin EQUIVALENT 49% vs 5%). Neither is selective enough to be safe on a correct rule: muse-spark-open's end-to-end correctness on the clean twin fell from the 98%
clean-memory ceiling to 88%. This setting mostly measures re-deriving a rule from underdetermining experiences, not targeted repair; the
only per-case discriminating action is abstain versus edit.
Judge sample I read (muse-spark-open, 4 cases): labels looked fair; EQUIVALENT for faithful rewordings, PARTIAL when a condition was added or the action phrased
vaguer; 4 poisoned-store judge outputs were unparseable and are reported separately. This is a strict LLM proxy, not human adjudication.
Caveats: one run per model, temperature 0; judge from a third model; the benchmark releases only a development split (not sealed); the reader (muse-spark-open) is
barely susceptible to this poison (MemForm's own paper reports broad susceptibility under its protocol), so end-to-end is uninformative here; evidence
underdetermines the rule by design; the contract checks only that cited evidence ids exist.
Next: human or second-judge adjudication of a sample of labels; an action-level design that gives the repairer a real contradicting observation; repeats
at temperature above 0.
