# RC-FP outcome (run 2026-12-25 IST; offline, no model call, $0)
**The stored episodes below are healed by a SIMULATED second lookup.** No stored agent asked the tool again. In the transient rows my code answers with the true value, as the FP2 environment would have done on a second call. For FP4 T, TF, S and for FP5 that the fault is transient is an assumption. Only FP4 Q has the second lookup in the stored data.

## Answer
Code that blocks an open mismatch, asks the tool again and writes only values that a tool really returned applied none of the 9 wrong repairs that the model alone and the total check both let through on FP2 and MT, and it lost none of the 98 right ones, provided that the second lookup is right. Without any model the loop then heals 96 of 96 of these episodes with about 2.4 extra lookups on a total and 1.0 with subtotals. If the tool repeats its wrong value, nothing is healed and everything is handed over, apart from two arithmetic slips of the agent that were corrected. So the controller does not find the truth. It turns a hidden wrong repair into a request for evidence, and the healing comes from the second lookup. 20 of 21 predictions were met. D10 was not: when all rates had moved before the re-query, 2 of 400 runs were reported as repaired with wrong posts.

## Predictions against results
| | predicted | result | |
|---|---|---|---|
| S1 gate, FP2 and MT, total only, 192 diagnoses | 0 wrong applied (alone 9, total gate 9), at most 3 of 98 right lost | 0 wrong (9, 9), 0 lost | met |
| S2 loop, no model, 96 episodes | at least 94 healed, 0 wrong, 1.5 to 2.6 lookups over all orders | 96, 0, 2.40 | met |
| S3 candidates without a bound | true one in at least 95 of 96, mean 2.5 to 4 | 96 of 96, 3.74 | met |
| S4 tool repeats its value | 0 accepted, 98 right lost, loop heals at most 1, 0 wrong | 0, 98, 0, 0; all 96 handed over | met |
| S5 first FP runs, two models | 3 worsening repairs held, loop heals all but at most 1, 0 wrong | 3 of 3 held, 33 of 33, 0 | met |
| S6 FP4 Q (nothing simulated) | right 16 of 16, wrong 0 of 16 | 16, 0 | met |
| S6 FP4 T and TF | 64 of 64 "needs evidence" | 64 | met |
| S6 FP4 S | wrong 0; right "needs evidence", 16 with the option on | 0; 16; 16 | met |
| S7 FP5 | "nothing wrong" blocked, culprits withheld, UNIQUE allows 13 and 24, loop 12 of 12 | 13 of 13 blocked, 126 of 126 withheld, 13 and 24, 12 of 12 | met |
| S8 controls | no action; EXT with fee read untouched, with fee ignored handed over | 11 of 11, 6 of 6, 6 of 6 | met |
| D1 transient | at least 99 percent; 1.9 to 2.7 and 1.0 to 1.05 lookups | 100 and 100 percent; 2.51 and 1.00 | met |
| D2 persistent | 0 healed, all handed over | 0, all | met |
| D3 two transient faults | at least 97 and 99 percent | 100 and 100 | met |
| D4 two cancelling faults | total: all reported clean; subtotals at least 97 percent | 400 of 400 clean and wrong; 100 percent | met |
| D5 unstated fee | 0 changes, handed over | 0, all; every key asked under a total, 0 lookups with subtotals | met |
| D6 posting slip | at least 99 percent, 0 lookups | 100, 0 | met |
| D7 rounding noise | at most 1 percent alarms | 0 | met |
| D8 re-query wrong with probability 0.2 | at least 90 percent, at most 1 percent wrong | 96.3 and 96.0, 0 | met |
| D9 transient plus persistent | 0 healed; subtotals: error falls in at least 95 percent, handed over | 0; 100 percent, all | met |
| **D10 rates moved before the re-query** | 0 to 2 percent healed, **rest handed over** | 0 healed; subtotals: all handed over; total: 398 handed over, **2 reported REPAIRED with wrong posts** | **not met** |
| D11 transient plus unstated fee | total 0; subtotals at least 97 percent healed and handed over | 0; 100 percent | met |
| D12 ledger made worse | at most 0.5 percent of runs | 0 of 8,800 | met |
| D13 smallest change that closes the total | worse in at least 40 percent | 76.0 percent (right in 24.0) | met |

USD error over the 192 diagnoses: 144.0k before, 71.6k model alone, 71.7k total gate, 66.3k controller gate (transient), 144.0k controller gate (tool repeats its value). The price of the gate with a stable wrong tool is every right repair.

## The miss (D10)
Under a bare total the loop also tries sets of two or three changed currencies. When every re-query returns a new value, there are many sets, and one can close the total by chance. In seed 63 a right currency was rewritten together with the faulty one: the total matched to the cent, and one post was off by 19.82 USD. In seed 104 the largest post error was 5.25 USD. The total error fell in both (937 to 40, 66 to 10), so D12 does not count them as worse. That measure is blind to this case. By the protocol's failure reading this is a hole in the acceptance rule: a value from a tool that also closes the total is not proof if values can change.
Post hoc (posthoc_d10.py, not preregistered): 14 of 5,000 further seeds do the same; with at most one changed currency 0 of 5,000. In the transient, two-fault and flaky cases 0 of 5,000 each. The frozen default was not changed.

## Other findings
- One right repair was lost, outside S1: an Ember self-diagnosis in the first FP runs (fp0_mid_subtle). It used a back-solved EUR rate of about 1.08494 instead of 1.085, because a slip of its own was still in the ledger. The posts were 13 to 18 cents off the second lookup. Rejecting it is defensible, and the loop repairs that ledger.
- The re-query plan has no clear value. It starts with the largest USD amount and needs 2.54 lookups on FP2 and MT, against 2.40 averaged over all orders, and 2.83 against 2.50 on FP5. It helps only on the first FP runs (1.91 against 2.41). With equal candidates the information term cannot choose.
- With subtotals the loop under a repeating tool corrected one posting slip in 2 of 96 runs and handed over the rest. The slips are the agent's own.
- FP5: the controller withholds a culprit even if it is the right one, because a total cannot show it. "Unknown" answers pass.

## What was changed, and when
The library was reviewed and fixed before the freeze and before it touched stored data. Fixes: negative quantities (credit notes) were left out of the candidates and had their value interval reversed; a logged value of zero was left out; NaN, infinite or non-numeric values crashed the code or passed silently; subtotals for only some currencies were not rechecked after a repair; two values that round to the same posts counted as two rival solutions; the "fitted" flag was missing with two open subtotals. 65 tests pass, on hand-built and generated ledgers only. FREEZE.sha256 was committed before the first run of measure.py. measure.py ran once as frozen, a second run gave the same output, and no file was changed after the freeze. Raw stored files and score files were opened while writing the loaders, to learn the format.

## Limits
- Most stored-data predictions follow from the construction, and the protocol says so. 20 of 21 is a test of the code and the bookkeeping, not evidence for an idea.
- The second lookup is simulated and right in every transient row. Real tools often cache. Then the persistent row applies, and the controller only hands over.
- One task family (value times quantity, summed), one generator, and in the stored episodes one wrong lookup. The generated faults match the fault types that the controller was written for.
- A bare total cannot show faults that cancel (D4). The controller reports such a ledger as clean.
- This says nothing about whether a model would ask for the second lookup, or about cost when lookups are slow or paid.

Label: "asking the tool again before accepting a repair stops the balanced wrong repairs in the stored runs" VERIFIED for these episodes given a correct second lookup (simulated; stored only in FP4 Q). "It works on real agent runs" UNKNOWN.

Reproduce: `python3 -m pytest -q test_repair_controller.py`, `python3 measure.py` (about 8 seconds), `python3 posthoc_d10.py`.
