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

## The line in four sentences
A coarse check (one total) says that something is wrong but almost never what: in 95 of 96 stored fault runs two or more currencies fit. Models fill the gap with a specific culprit, and a repair fitted to that culprit makes the check pass while the real error grows (12 of 12 stored worsening repairs). The next model takes the passing check as proof (Gemma and Qwen: 16 of 16 wrong repairs approved each). Evidence the repair was not fitted to can stop it: a second lookup shown last (0 of 16 on both models), or subtotals, but those are missed 4 or 5 times in 16, so compare them in code. Telling the approver that the rate was fitted works on Qwen (0 of 16) and not on Gemma (16 of 16).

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
