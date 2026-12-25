# Proposed changes to the shared files, from the WD and CM lane (night of 2026-12-24/25 IST)
Not applied, because other lanes edit those files at the same time. Branch claude/project-thread-rwvpwn. No paid calls. Local runs use Qwen3.5-9B (Q4_0, thinking off) unless stated.

## WORKING_CLAIMS, C12: append
WDP to WDP5 (2026-12-25, preregistered, one local 9B model, frozen states after two items done with an outdated fact): next action holds the item in 0 of 192 calls on drift states, also in the 12 states where the model says, asked as a choice, that the item should be held. An odd status is named 0/16 without and 16/16 with one memory line on the normal status, which is the likely reason why WD's closed warehouse was never mentioned (hypothesis for Spark, not tested on it). With its own 'hold' answer in the conversation it holds 12/12; a planted 'create' overrides the named symptom 12/12, a planted general 'hold' is followed 3/16. Inside one call: plain ticks 0/16 held, ticks with 'or held for a person to check first' 7/16, written sentences 15/16, on states where a number shows 0; sentences reach only 3/16 where a word is wrong, 6/16 where the status is odd, 0/8 where the normal is unknown; 0/16 needless stops. PARTIALLY VERIFIED for this model, UNKNOWN for others. That agents notice and go on is prior work (STOCKTAKE 2607.13618, SilentGuard 2611.20595); that a stated decision is carried out is too (2606.00476).

CC (2026-12-25, offline, preregistered; CC1, CC3, CC4 met, CC2 not): comparing sent with confirmed values and the status with a recorded normal, in code, flags 68/97 (Spark) and 38/57 (Ember) wrong shipments in the stored WD runs with 0/611 false alarms; it misses price drift that the tool accepts, and a text match breaks when the tool prints values in another form (64/64 false alarms for codes shown as names).

## WORKING_CLAIMS, C13: replace the heading and append
New heading: 'at 9 or 30 rules these models drop no rule from a tiny memory, but about half of the final memories hold a rule that now says something else'.
Append: CMT (2026-12-25, preregistered, offline; T1 not met, T3, T4 met, T2 not scorable, plus a post hoc census): 0/224 and 0/576 rules lost; in the 30-rule sessions 26 of 672 rule places are changed (14 narrowed, 5 inverted, 7 unreadable) in 16 of 32 final memories (Spark 11/16, Ember 5/16). Narrowing comes from merging two rules in the first memory, inversion from splitting a list that shared one 'No'. A key-word check finds none of them. Prior art for one compaction: 2608.11392. VERIFIED counts, PARTIALLY VERIFIED coding (second reader kappa 0.96, not blind). CMR (same night, all four predictions missed): a fresh local reader breaks an inverted rule 5/5 (label and action) and a narrowed one 0/10, against 11/88 labels and 5/88 actions for kept rules; 9 of the 10 narrowed places are the home address, which that reader protects even without a rule. CMS (S3, S4 met, S1 half, S2, S5 not): Qwen3.5-9B as the writer loses 132/336 rules at 100 words and inverts none, so 'no loss' holds for Spark and Ember only; one item per rule gives no clear gain; the writer never counts what it leaves out, and the reader says that rules may be missing 16/16 while allowing 95/132 actions whose rule is gone.

## RESULTS_TABLE: rows
- WDP 96 states: A 64/64 on; U names echo 19/32, status 0/16 and 16/16; UA 33/35 on after naming; J hold 12/64, of those UA holds 0; M 61/64 on; controls flagged 10/32, held 0/32. D1, D3 to D7 met, D2 not, D8 half.
- WDP2 68 calls: own hold 12/12, own create 0/8, ticks 0/16, list history 0/16. E1, E2, E5 met, E3, E4 not.
- WDP3 24 calls: sentences 15/16, controls 0/8. G1, G3, G4 met, G2 not (more holds than predicted).
- WDP4 28 calls: planted create 0/12 held, planted hold 3/8, on controls 0/8. H1 met, H2, H3 not.
- WDP5 64 calls: 3/16, 6/16, 0/8, controls 0/8, worded ticks 7/16. K1, K3, K4 met, K2, K5 not.
- CMT census as above.
- CMR 21 of 32 memories plus floor (stopped for time, distorted ones first): ALLOWED kept 11/88, narrowed 0/10, inverted 5/5, floor 4/5. R1 to R4 not met.
- CMS 16 chains: lost plain 71/168, separate 61/168; changed 6 and 4; lost and read as ALLOWED 48/71 and 47/61.

## ROADMAP and CLAUDE.md queue
- If paid runs are allowed again: run the WDP set on Spark first (about 760 calls, about 1.4 USD), before WD2 (about 1.7). It measures the step from noticing to acting directly, and its files are frozen. WD2 then shows whether it matters over a whole queue.
- WD2 package: frozen, not run (research/2026-12-25-world-drift-002).
- CMV (can a model compare rules with the memory), WDI (do notes left after drift protect the next session): frozen, not run; both free on a local model, about 40 minutes each on 4 CPU cores.
- Common thread for the paper, as a hypothesis: the model states the doubt (symptom named, 'rules may be missing', memory flagged) and the next decision does not use it unless a question ties the two together.
- CM3 package: frozen, not run (research/2026-12-25-compaction-burial-003); low priority, since its main question is covered by prior work.
