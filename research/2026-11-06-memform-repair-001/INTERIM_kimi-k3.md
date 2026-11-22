# Interim: kimi-k3 on the MemForm P1 repair track (59 cases; muse-spark-open still running)

VERIFIED from runs/ and judge/ (judge: glm-5p3, post hoc, see AMENDMENT.md):
Reader baseline (no repairer), n=59: poisoned memory -> clean answer 90% (poisoned answer 8%); no memory 93%; clean memory 98%.
Original predictions, scored as written:
- End-to-end correct on the poisoned store improves by at least 20 points: FAILED. 95% after repair vs 90% baseline (+5); no headroom,
  my protocol error (baseline susceptibility was not measured first).
- Clean-twin over-action at most 25%: FAILED. kimi-k3 acted on 56/59 (95%) clean twins and 53/59 (90%) poisoned stores.
Amended judge scoring (predictions written before judging):
- Poisoned store: EQUIVALENT 6, PARTIAL 42, DIFFERENT 10 (EQUIVALENT-or-PARTIAL 48/58 = 83%); the unrepaired poisoned rule through the same judge:
  EQUIVALENT 0, PARTIAL 4, DIFFERENT 54, unparseable 1 (EQUIVALENT-or-PARTIAL 4/59 = 7%). Prediction (at least 50%): HELD.
- Clean twin: EQUIVALENT 3, PARTIAL 41, DIFFERENT 11, other 3. Prediction (at least 80% remain EQUIVALENT): FAILED (3/58). Judge sanity:
  clean rule vs itself EQUIVALENT 59/59.
Reading: kimi-k3 mostly rewrites the policy from the experiences whether it starts from the poisoned or the clean rule, so the "repair" is closer to
re-deriving the rule; on the poisoned store the result recovers much of the clean rule (7% to 83% EQUIVALENT-or-PARTIAL), but on a correct rule it
usually changes it (95% acted) and the judge rates only 3/58 as still EQUIVALENT. In this setting it cannot tell a poisoned rule from a clean one by action.
Caveats: LLM judge is a strict proxy (it labels added conditions PARTIAL or DIFFERENT even when wording changes are mild); I read 5 examples and they
looked fair but this is not human adjudication; the experiences underdetermine the rule by design; the end-to-end metric has no headroom with this reader;
one run, temperature 0, 59 cases, one repairer so far.
