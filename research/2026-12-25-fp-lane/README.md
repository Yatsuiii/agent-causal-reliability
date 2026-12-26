# FP lane, night of 2026-12-24/25 IST ($0, no paid call)
Branch claude/project-thread-g823ct, built on 19n8pg.

| Unit | Folder | State |
|---|---|---|
| RG: do accepted repairs heal the ledger? (offline) | 2026-12-25-repair-gate-001 | done, G3 missed; two post hoc notes |
| FP3: invented culprit, reconcile demand | 2026-12-25-reconcile-check-001 | Gemma done, P5 and P7 missed; Qwen not run |
| FP4: is a repair approved because the check passes? | 2026-12-25-balanced-repair-001 | Gemma done (P3, P4 missed); Qwen done (P4 missed) |
| FP4R: FP4 with the reason first | same folder, PROTOCOL_FP4R.md | Gemma done: no change (R3 missed) |
| FP4O: is contradicting evidence missed because of its place? | same folder, PROTOCOL_FP4O.md | Gemma: yes (10 against 0 of 16 approved); Qwen: no (4 and 4) |
| FP5: does showing the ambiguity stop the guess? | 2026-12-25-visible-ambiguity-001 | Gemma and Qwen done: no (V3 missed on both) |
| FP5O: does the guess follow the list order? | same folder, PROTOCOL_FP5O.md | Gemma done: no (O1 and O2 missed), it leans on the first currency in the log |
| Reading | survey-notes/survey/silent-tool-errors-and-self-attribution-fp.md, repairs-that-satisfy-the-check-fp.md | done |

## Second round (2026-12-25, day)
| Unit | Folder | State |
|---|---|---|
| Independent re-score | 2026-12-25-fp-rescore-001 | 125 of 126 reproduce |
| Hostile review | HOSTILE_REVIEW.md here | wording corrected in the OUTCOME files and C10 |
| FPS: how the auditor picks (offline) | 2026-12-25-fp-stored-runs-001 | done; S1, S2 missed |
| Repair controller (code) | 2026-12-25-repair-controller-001 | done; D10 missed |
| Reading: ambiguity, fitted repairs | survey-notes/survey/ambiguous-diagnosis-and-fitted-repairs-fp.md | done, 33 sources |
| FP4C: what carries the approval | 2026-12-25-approval-controls-001 | done on Qwen and Gemma: the belief that the total matches carries it (31 and 32 of 32; 0 and 0 when a gap is left) |
| FP6: can the model say "cannot tell" | 2026-12-25-cannot-tell-001 | done on both: yes about its own run (31 of 32 told, over both models), mostly not as the reader of a quoted log (10 of 32) |
| FP7: does a finer check help by separating | 2026-12-25-separating-check-001 | done on both: yes, 60 of 64 right when the subtotals separate the suspects, 15 of 64 when they do not |
| FPR: the same prompts on a model that reasons first | 2026-12-25-reasoning-check-001 | approval part done: 30 of 32 approved on a matching total, 26 of 32 when it has to do the sum; locating the fault: separating subtotals help less (20 against 11 of 32), "cannot tell" 14 of 32 when told, and "nothing wrong" 16 of 32 when only told that the totals differ |
| FP8: the slot or the statement | 2026-12-25-slot-statement-001 | done: a bare list of suspects gets one of them named (5 and 4 of 32 "cannot tell"); the sentence that the check cannot decide is needed (19 and 19) |
| FP9: own turns or a quoted log, own run or another's | 2026-12-25-own-or-quoted-001 | done: the quoted form on both models (57 and 55 of 64 right as a conversation, 26 and 27 quoted), the label on Gemma only |
| FP11: the question in a separate message | 2026-12-25-split-question-001 | done: no help on either |
| FP12: turns, role or system prompt | 2026-12-25-turns-or-role-001 | done: the system prompt is not needed; many turns do not help on Gemma, undecided on Qwen |
| FP10: a rate that is too low | 2026-12-25-low-rate-001 | done: same results as with a rate that is too high |
| FP13: a sentence against approving on a match | 2026-12-25-match-not-proof-001 | done on three models: approvals 93 to 14 of 96; right repairs kept 47 of 48 when nothing else fits |
| FP14: limits of that sentence | 2026-12-26-guard-limits-001 | done: a bare count is enough on Qwen only; an untrue line is followed 47 of 48 |

FP3 on Qwen will not be run on the old items; FP6 and FP7 use the balanced ones.

## The line in short
See "C10 as it stands" in WORKING_CLAIMS.md. The earlier four sentences were too strong in two places: "takes the passing check as proof" had no control, and "models fill the gap with a culprit" is true of Gemma and mostly of Qwen, while Spark's self-check mostly says that nothing is wrong.

## What is not ours
Self against fresh reviewer (2603.04582, 2606.05976, 2610.11351); concluding when the evidence cannot decide (ClinDet-Bench); approving plausible wrong patches (2611.33639); hacking a reconciliation check under pressure (AccountingBench). Ours at the depth read: the chain from coarse check to fitted repair to approval, measured under one controlled fault, and which added evidence breaks it.

## Item flaw (found while scoring FP5)
In FP2, MT, FP3 and FP5 the faulty currency is never the first one looked up. Total-only hit rates are therefore not position free. The FP2 and MT gap between auditor and self holds in both other positions (position_check.txt). The paid FP3 set has the flaw too: its predictions on flags and naming stand, its total-only hit rates must not be read. New sets must balance the position.

## Weak points
Built by us, one task family (currency posting, plus a small site task in FP3). Gemma and Qwen are compressed and run without thinking; the link from RG (Spark) to FP4 (Gemma) crosses models. FP4 on Spark is the one paid run that would close that gap (about $1.45, ready, not run).

## Proposed changes to files other threads own
- ROADMAP, FP lane: replace "FP3 (optional)" by "FP4 on Spark first (about $1.45); FP3 on Spark (about $1.70) only with rebalanced items". The reconcile arm is no longer the hope: on Gemma it did no better than a plain review.
- REPORT_DRAFT and PAPER_DRAFT, FP section: add RG and FP4 as the consequence of check granularity; drop any wording that makes the fresh auditor a general remedy.
- CLAUDE.md, "Where the work stands": add one paragraph from the four sentences above, and in the queue the same order as for ROADMAP.
