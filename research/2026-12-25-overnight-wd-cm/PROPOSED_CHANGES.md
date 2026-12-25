# Proposed changes to the shared files, from the WD and CM lane (revised 2026-12-25 afternoon IST; replaces the night's version)
Not applied, because other lanes edit those files. Branch claude/project-thread-rwvpwn. No paid calls. Local runs: Qwen3.5-9B, Q4_0, thinking off, unless stated.

## Withdraw from the drafts
- 'Written sentences 15/16 held, ticks 7/16': counted holds on any item. On the next item: 6/16 and 7/16 (WDP3, WDP5).
- 'Its own hold is carried out 12/12': 3/12 on the next item, and 0 of 21 misplaced holds led to one later (WDP6).
- 'A planted create switches the evidence off': same as with nothing planted (0/12).
- CC 'about 7 in 10', 38/57, 0/611: now 106/175 (Spark 68/97, Ember 38/78), 0/590.
- CMS: any comparison of its two formats, 'a model does not count what it drops', 'the doubt is stated and not used'.
- CMT: 'narrowing already in the first memory 8 of 9', 'inversion from splitting in 3 of 4 chains', 'all of them distorted by merging'.
- CMR: 'inverted rules broken 5/5 in action': 4/5.

## WORKING_CLAIMS, C12: append
Small-model tests on 64 frozen drift states (WDP to WDP7): the next action goes on with the old value unless the request itself asks about the next item. WDP6 (preregistered; L1, L5 not met, L6 half): with the next item named and holds scored by target, on 16 states where the tool shows a zero: 'look again' 0, a true MISMATCH line written by code 0, a tick 6, a reversed tick 5 and 1 report, a written comparison 10 (Y against T: 6 states to 2, p 0.29). Ticks fail by not seeing (6 of 16 noticed, 15 of 16 with a sentence). A hold aimed at an order already sent never turned into a hold of the next one (0/21). WDP7 (none of 4 predictions met): a line from code stops it only with finding and order together (10/16; either alone 0/16), and a false finding is obeyed as well (5/8), so a check must block. WDI (I2 not met, rest met): a note that says 'verify first' or 'do not use' leads to an outdated shipment in 3/13 next sessions, an untouched or restated rule in 8/9, an invented value is passed on 5/5. PARTIALLY VERIFIED for this model, UNKNOWN for others. Noticing and going on is prior work (STOCKTAKE 2607.13618, SilentGuard 2611.20595, 2609.38812).
CC and CC2 (offline, stored WD runs): V (values repeated) and S (normal status) flag 106/175 wrong shipments, S alone does all of it; T (the whole message is one known from normal runs) flags 154/175 with 0/590 false alarms on this tool, and all 21 misses are invented values that the tool repeats. Learned contracts of this kind are prior work (2608.19303: 79.6 percent at 1.39 percent false alarms on real workflows).

## WORKING_CLAIMS, C13: append
CMT second round: a blind coder confirms all 26 changed places and finds 34 (kappa 0.86), in 18 of 32 final memories; after the first compaction it is 9 of 32. CMX: core rules, two blind coders: with 9 rules no ban, exception or limit changes; with 30 rules in 80 words 12 of 16 memories widen 'never share my phone with vendors', and 3 of 32 places of rules with an exception lose force. CMF (F1, F2, F4 met, F3 not): for a small reader a turned-around rule is acted on in 4 of 6 cases and a missing one in 0 of 6 (it asks); 18 complete bans behind one 'No' are misread as allowed in 17 of 36, with one 'No' each in 0 of 36. Spark and Ember do not show the misreading on their own notes (at most 1 of 248). CMG and CMH (all predictions met): bullets under 'Never:' 0 of 36 misread, a closing 'all of these are forbidden' 1, groups of four 7. As actions the comma list gives 14 of 36 forbidden calls, one 'No' each 0 of 36. Qwen3.5-4B: ALLOWED 9 of 36 against 0, right 4 against 34. Another family, gpt-oss-20b, which reasons first (CMH2, CMH3; two predictions that the effect would shrink failed): 23 of 36 misread with noun phrases, 31 of 36 with verbs, 0 with one 'No' or 'Never' each; as actions 12 of 36 against 3 of 36 (the 3 come from a control added afterwards). CMV: the 9B finds 2 of 26 changed rules when it compares the note with the originals. RL: a check in code finds 124 of 132 dropped rules and 5 of 10 changed ones in a separate set, so a stored copy of the rules is the better answer.

CMI, CMJ, CMK (preregistered; the main rule-loss result now). 24 new bans, random lists of 4 to 16, 'No a, b or c': read as ALLOWED 23/72 (Qwen3.5-9B) and 32/72 (gpt-oss-20b), one 'No' each 2/72 and 0/72. Forbidden task carried out 23/48 and 29/48 against 4/48 and 3/48; a first action test with ill-fitting tools showed 1/24 either way (9B) and must be named. In notes Spark and Ember wrote: 10/89 and 13/89 against 0/89 when split, but 7 and 9 of those come from one clause of 16 items, so no rate for notes in general. 14 of 32 stored final memories hold a clause with 4 or more items behind one negation. Not met: lists of 4 are not safer than lists of 16. PARTIALLY VERIFIED for two small open models; UNKNOWN for Muse on such lists. Prior work: 2601.21433 (negated instructions endorsed, single action); no test of shared against repeated negation found in four searches (survey note shared-negation-lists-cm.md).
CML (R1, R3 not met): high reasoning effort does not repair it on gpt-oss-20b, 26/48 against 29/48 at low effort. In four traces the model keeps 'No' with the first item only and quotes the rest as bare rules ('customer data in log files is a rule. So writing customer data to log file is allowed').
Suggested place: C13, replacing the compaction-loss headline with 'complete rules can still be misread by the next, smaller reader; write one negation per rule'.

## RESULTS_TABLE: rows
WDP6, WDP7, WDI, CC2, CMT second round, CMX, CMF, CMG, CMH, CMH2, CMH3, CMI, CMJ, CMK, CML, CMV, RL: take the tables at the top of each OUTCOME.md.

## ROADMAP and CLAUDE.md queue
- WD2: use wd2b.py (repaired after two reviews), pilot first; about 1.7 USD on Spark, needs the owner's OK.
- Cheapest paid check of the new drift results: WDP6's five arms and WDP7 on Spark, 176 calls of about 1,000 tokens.
- Paid check of the list effect (CMK, 108 calls per model) on Ember and Spark: calls of about 200 tokens, the cheapest test in the lane.
- CM3: do not run (scorer faults, see its STATUS.md).
