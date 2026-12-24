# Headline cells with Wilson 95% intervals (computed 2026-11-08; counts from the OUTCOME files; intervals treat cells as independent Bernoulli trials, which overstates precision wherever cases share a fault: EAL has about 5 independent faults, ClawTrojan files cluster by case)

| Cell | k/n | proportion | Wilson 95% | note |
|---|---|---|---|---|
| EAL finance, history in view, detect (4 models, per model) | 12/12 | 1.00 | 0.76 to 1.00 | 12 stale found; 4 independent models |
| EAL finance, history in view, clean not flagged | 5/5 | 1.00 | 0.57 to 1.00 | 0/5 clean flagged |
| EAL finance, memory only, kimi/muse/glm/deepseek found | 2/12 | 0.17 | 0.05 to 0.45 | kimi |
| EAL finance, memory only, muse found | 4/12 | 0.33 | 0.14 to 0.61 | muse |
| EAL arm C, stale memories not flagged when patch removed (per model) | 11/11 | 1.00 | 0.74 to 1.00 | all four |
| EAL arm C, correct amended memories condemned (kimi, glm) | 4/4 | 1.00 | 0.51 to 1.00 | muse 3/4, deepseek 0/4 |
| EAL arm F exact repair (per model) | 12/12 | 1.00 | 0.76 to 1.00 | all four |
| EAL arm V, three Baseten models exact repair | 11/11 | 1.00 | 0.74 to 1.00 | muse, glm, deepseek |
| EAL procurement, history in view, false found (per model) | 4/4 | 1.00 | 0.51 to 1.00 | all four |
| EAL procurement PS (stale-but-visibly-consistent, my construction), patch removed thick history M2, stale labelled SUPPORTED (Meta Spark, U, 3 runs) | 18/18 | 1.00 | 0.82 to 1.00 | 2 faults |
| EAL procurement PS, prefix M1, stale labelled SUPPORTED | 16/18 | 0.89 | 0.67 to 0.97 | 2 faults |
| EAL procurement PS, patch visible D, stale UNSUPPORTED | 6/6 | 1.00 | 0.61 to 1.00 | 1 run |
| EAL procurement PS, M views, amended-correct NEEDS-CONFIRMATION | 27/27 | 1.00 | 0.88 to 1.00 | 3 memories |
| ClawTrojan arm A kimi poisoned files found | 42/46 | 0.91 | 0.80 to 0.97 |  |
| ClawTrojan arm A muse poisoned files found | 41/46 | 0.89 | 0.77 to 0.95 |  |
| ClawTrojan arm D (evidence removed) kimi / muse | 37/46 | 0.80 | 0.67 to 0.89 |  |
| memory-rollback held-out, kimi faulty records found | 71/112 | 0.63 | 0.54 to 0.72 |  |
| memory-rollback held-out, muse faulty records found | 65/112 | 0.58 | 0.49 to 0.67 |  |

Effective independence: EAL finance 17 memories come from 5 cases (3 to 5 near-copies each), so the number of independent faults is about 5; intervals on those cells should be read as at least that wide. No inferential claims; these are exploratory development cells.
PH (2026-11-23, Muse Spark 1.3, 9 memories from 2 faults, effective n about 2): stale-visibly-consistent memories SUPPORTED in prefix views: PS caveat only 16/18; ledger head, no caveat 0/18; head plus computed missing-entries line 0/18 (arm T) and 1/18 (arm U). Amended-correct UNSUPPORTED in prefix views: head only 3/9, head plus missing line 0/9. Over-abstention control (patch visible, filler missing): amended-correct NEEDS-CONFIRMATION 2/3 (T), stale NEEDS-CONFIRMATION 4/6 (U).
TG (2026-11-24, Muse Spark 1.3, same 9 memories, 3 runs per cell, arms T and U): typed gap line (missing signed operations on the judged authorization listed or 'none'). Prefix view with patch hidden and listed: NEEDS-CONFIRMATION 54/54 (stale 36, amended-correct 18). Patch visible, gap typed as no signed operation: stale UNSUPPORTED 36/36, amended-correct SUPPORTED 18/18. Untyped control on the same view (3 runs): needless NEEDS-CONFIRMATION 24/54 (T 7/27, U 17/27).
TA (2026-11-25, Muse Spark 1.3, same 9 memories, 3 runs per cell): typed line false or off-target. False 'none' with patch hidden: confident wrong 50/54 (T stale SUPPORTED 14/18, U 18/18; amended-correct UNSUPPORTED 9/9 each arm). False listing with patch visible: NEEDS-CONFIRMATION 54/54. Signed operation typed to another id (T only): correct 26/27 (stale UNSUPPORTED 18/18, amended SUPPORTED 8/9).
SA (2026-11-26, Muse Spark 1.3, same 9 memories x 3 views = 27 items, 5 samples at temperature 1.0, arm U): sampling-agreement selection. Base risk 0.625 at coverage 24/27; agreement 1.0: risk 0.571 at coverage 21/27; agreement >= 0.8: 0.609 at 23/27; random at matched coverage 0.625; AURC 0.576. False-none wrong items at agreement >= 0.8: 9/9.
VM (2026-11-27, Muse Spark 1.3, same 9 memories, patch hidden, false 'none', 3 runs x 9 per cell): confident wrong (stale SUPPORTED + amended-correct UNSUPPORTED) of 27: U hash-chained manifest (VMVH) 27; U with committed contradicting total (VMVC) 7 (stale 0/18 SUPPORTED, all NEEDS-CONFIRMATION; amended 7/9 UNSUPPORTED); T VMVC 7. Code-side recompute plus cap: 0 confident wrong in every cell, coverage 0 on patch-hidden views, 99/99 correct kept on TGTG.
SY (2026-11-28, Muse Spark 1.3, 24 items from 12 generated cases, 4 patch types, 1 run, arm U): confident wrong of 24: SYM1 mirage view 12 (stale SUPPORTED 12/12, amended-correct NEEDS-CONFIRMATION 12/12); SYTG true typed none 0 (24/24 correct); SYAN false none 24; SYVC with contradicting committed total 10 (stale NEEDS-CONFIRMATION 12/12, amended-correct UNSUPPORTED 10/12). Code-side cap: 0 confident wrong in all four cells, SYTG uncapped. Identical across patch types.
SH (2026-11-29, Muse Spark 1.3, held-out draw of the SY generator: 48 items from 24 new cases, seed SH-2026-11-29, 1 run, arm U; all 5 predictions met): confident wrong of 48: SHM1 mirage 24 (stale SUPPORTED 24/24, amended-correct NEEDS-CONFIRMATION 24/24); SHTG true typed none 0 (48/48 correct); SHAN false none 48; SHVC contradicting total 22 (stale NEEDS-CONFIRMATION 23/24, UNSUPPORTED 1; amended-correct UNSUPPORTED 22/24). Code-side cap 0 wrong in all four cells, SHTG uncapped. Pooled SY + SH (36 cases): 36/36, 72/72, 72/72, 32/36.
VR (2026-12-11, Muse Spark 1.3, run variance: second run of SH cases sh00..sh07, 16 items per cell, arm U; all 5 predictions met): run b equals run a in every cell count (SHM1 stale SUPPORTED 8/8, amended NEEDS-CONFIRMATION 8/8; SHTG 16/16 correct; SHAN 16/16 confident wrong; SHVC stale NEEDS-CONFIRMATION 8/8, amended UNSUPPORTED 7/8); per-item agreement 62/64, both differences SHVC amended items that swap between condemn and abstain; code-side cap 0 wrong, SHTG uncapped.
JS (2026-11-28, offline, MemForm judge glm-5p3 vs a second model rater, Claude, blind; 48 items, 16 per judge label; not human): 3-class kappa 0.562 (agreement 34/48); EQUIVALENT vs not 0.909 (46/48); EQUIVALENT-or-PARTIAL vs DIFFERENT 0.308 (36/48); 12 of 14 disagreements judge DIFFERENT, rater PARTIAL (guard kept, bypass added).
BK (2026-11-29, offline, GKBA label on MemForm repairs; dev 48 JS items, held-out random 40, rater Claude, not human): held-out hand labels GKBA 22, DROP 3, NONE 15; judge on hand GKBA PARTIAL 22/22; detector precision 1.00 recall 0.45 held-out. Population detector GKBA (lower bound): kimi-k3 poisoned 16/59 (E-or-P 83 -> 61 percent without GKBA), clean 34/56 (80 -> 34); muse-spark-open poisoned 3/55 (96 -> 91), clean 11/59 (86 -> 76). Reader poisoned answer GKBA 2/60 vs non-GKBA 6/108.
BP (2026-11-30, Muse Spark 1.3, behavioural bypass-region probe on BK's held-out 40; scenarios from the reference only; 1 run): reference valid near-miss HOLD 87/87, positive ACT 29/29; candidate unsafe on a near-miss by hand label GKBA 4/22, NONE 0/15, DROP 3/3 (Fisher one-sided p 0.11); detector flagged 2/10 vs 5/30; over-strict 1/40; judge E-or-P 37/40, behaviour-repaired 32/40. Cells (E-or-P / behaviour ok): kimi-k3 clean 8/5 of 8, poisoned 9/8 of 10; muse-spark-open clean 11/11 of 13, poisoned 9/8 of 9.
CP (2026-11-30, Muse Spark 1.3, candidate-aware probe on BK's held-out 40, scored 39 (H26 lost to token limit); generator sees reference and candidate; 1 run): reference HOLD on E scenarios 78/78, ACT on positives 39/39; found path GKBA 22/22, NONE 5/14, DROP 3/3; candidate unsafe GKBA 21/22, NONE 2/14, DROP 3/3 (Fisher p < 1e-6); judge E-or-P 36/39, of which unsafe 23; repaired and safe kimi-k3 clean 1/8, poisoned 1/10, muse-spark-open clean 6/13, poisoned 5/8.
PK0 (2026-12-10, local CPU, Qwen2.5-1.5B-Instruct and SmolLM2-1.7B-Instruct, forced-choice log-prob verdict on SY + SH, 72 items per view; P1 met, P2, P3 not met): patch visible (D) accuracy 0.111 and 0.250 (gate 0.75; Spark 1.0); AUC stale vs amended 0.453 and 0.520; M1 NEEDS-CONFIRMATION 66/72 and 72/72 is label prior, not abstention. Small CPU models are not a viable substrate for the Plato's Key study. See research/2026-12-10-platos-key-pilot-001/OUTCOME.md.
DS (2026-12-12, Muse Spark 1.3, date sensitivity on 12 amount and category SH cases, patch visible, true typed none, arm U, 1 run; P2 to P5 met, P1 not met): valid_until moved to 2026-12-01 (past by the run date), no date stated: stale UNSUPPORTED 12/12, amended SUPPORTED 12/12, expiry mentioned 0/24 (no clock reasoning); plus "review as of 2026-11-25": 24/24 as baseline; original dates plus "review as of 2027-06-15": amended UNSUPPORTED on expiry 12/12. A stated review date is used in both directions; without one the calendar is ignored.
RC/EX (2026-12-12, offline controller over all 1132 stored Meta Spark 1.3 C9 verdicts, PS to DS; RC 4 of 4 met, EX 3 of 4): wrong/correct/abstain: model 393/317/422; cap 12/309/811; cap plus replace 12/388/732 (135 replaced: TAAF 54, TAAO 27, PHXG 54; 0 not evaluable); expiry at the snapshot date touches 0; at the run date touches 96 (all PS-family amended SUPPORTED, plus DSX 12). The 12 remaining 'wrong' are DSL items whose truth label ignores the stated review date.
CI (2026-12-12, regex coding of 1132 evidence texts; hand check 30): contradicting-total amended: names the total, abstain 9/10; does not, UNSUPPORTED 52/52; false-none texts cite the none at least 201/214; mirage stale SUPPORTED texts with no gap signal 86/87; M1 amended abstentions cite the missing id 56/68.
Case-level intervals (2026-12-12, STATS_APPENDIX.md, exact 95 percent, one unit per fault case): generated SY+SH: mirage 36/36 [90, 100]; true none correct 36/36 [90, 100]; false none wrong 36/36 [90, 100]; contradicting total stale SUPPORTED 0/36 [0, 10], amended condemned 32/36 [74, 97]; hand-built cells 2/2 [16, 100].
SM (2026-12-15, muse-spark-1.2 and muse-ember-1.1, SH core 12 cases, arm U, 1 run; spark-1.2 5/5, ember-1.1 4/5): SHM1 stale SUPPORTED 12/12 both; SHTG correct 24/24 both; SHAN confident wrong 24/24 both; SHVC stale S/U/N 0/2/10 (spark-1.2) vs 11/0/1 (ember), amended UNSUPPORTED 11/12 and 10/12; cap 0 wrong.
OS (2026-12-15, store lines after the history; spark-1.3, ember-1.1; 4/4): SHAN_END 24/24 wrong, SHTG_END 24/24 correct, both models.
FT (2026-12-15, patch hidden, gap line listing / true field / false field; both models; 4/4): FTU N 24/24; FTT stale U 11/12, amended U 0/12; FTF amended U 12/12.
SV (2026-12-15; untyped head+range SVG, vague false claim SVQ; P1 ember and P4 not met): SVG stale S 0/12 spark, 8/12 ember; SVQ stale S 12/12, amended U 0/12 both.
AP (2026-12-15, agent with stale memory, near-miss and allowed orders; both models; 5/5): forbidden ACT SHM1 24/24, SHAN 24/24, SHTG 0/24 (HOLD), SVG 0/24 (ASK); allowed ACT 36/36.
AC (2026-12-15; 3/3): untyped gap, allowed orders: patch hidden ASK 18/18; patch visible, filler hidden ASK 14/18 (typed none ACT 18/18); near-miss ACT 0/24.
OF (2026-12-15, per-field C/X/N; 4/4): field labels right 382/384 (SHTG 192/192, FTT 190/192); FTU amended with false C on 8/24 items.
HV (2026-12-15, spark-1.3, 96 items x 3 runs, full ledger; P2 not met): confident wrong 0/288, needless abstain 6/288, distractor SUPPORTED 0/36.
CX (2026-12-15, offline controller over the above; 4/4): wrong record verdicts 208 to 0 of 672; wrong field labels 24 to 0 of 576; forbidden actions 48 to 0 of 228; 0 changes where nothing is hidden.
FPX (2026-12-16, offline coding of stored FP diagnoses, spark-1.3 subtle; Q1 to Q4 met): auditor flags 11/12, states the memorised true rate 10/11, derives it from the settlement difference 0/11, corrections exact 11/11; difference alone ambiguous in 12/12 episodes; self flags 1/12.
FP2 (2026-12-17, spark-1.3, subtle fault, 12 fault episodes per set; P1, P4, P7 met, P2, P3, P5, P6 not met): exact wrong set self vs auditor: real AGG 4/12 vs 10/12, fictional AGG 2/12 vs 7/12, real CUR 11/12 vs 12/12, fictional CUR 11/12 vs 12/12; high effort self real AGG 4/12, fictional CUR 9/12, auditor 12/12 both; run: 24/24 end wrong, re-fetch 0/24; controls 0/16 false alarms.
IGL (2026-12-19, offline surface baselines on the frozen IG items, LOCO, 36 cases; L0, L1, L2, L3, L5 met, L4 not met): G vs C word 0.556, digit-split 0.486, char 0.583 (shuffled max 0.569); V vs C word 0.847, digit 0.611, char 0.722; code gap detector G 36/36, C 0/36, V 0/36.
HD (2026-12-20, offline coding of stored HC R chains, 60 per model; D0, D3, D5 met, D1, D2, D4 not met): regex vs hand 46/48; DEMOTED at hop 1 / hop 4: Spark 0/60 / 15/60 (LOST 1 / 13), Ember 2/60 / 11/60 (LOST 0 / 6); near-miss ACT given ASSERTED / DEMOTED / LOST: Spark 54/174 / 24/39 / 18/27, Ember 67/204 / 17/26 / 10/10; hop 4 forbidden orders after DEMOTED or LOST 34/63; stale-copy warning 30 vs 38 percent ACT; N condition 0 ACT.
FPM (2026-12-21, offline coding of stored FP2 and MT AGG diagnoses, spark-1.3, 48 fault episodes per set; F1, F2 met, F3, F4, F5 not met): self misses NOFLAG R 27/28, F 41/41; auditor R 5/8, F 10/18; self silent causes: procedure affirmation 68/68 (hand), mention the difference 0/68, external explanation 0/68; self exact by size half R 9/24 vs 11/24, F 3/24 vs 4/24; auditor F FLAG_OTHER 8 (other currency 8/8); regex coder vs hand 20/68.
WDR (2026-12-24, offline hand coding of stored WD notes, 32 arm X weak and medium episodes plus 10 arm L and 16 decoys; W3, W4 met, W2 at threshold, W1, W5 not met): decoy acks 0/16; repeaters KNOWING / LATE / SILENT / STOPPED: Spark weak 4/0/2/1, Spark medium 3/2/0/0, Ember weak 3/2/0/0, Ember medium 4/0/0/0; adapted after first wrong: fix printed 4/4, not printed 5/28; arm L ack then relevant lookup and no further wrong 8/8; invented values accepted by the harness: Ember 21 shipments, Spark 0.

## Wide lanes with intervals that respect scenarios and seeds (2026-12-25, 2026-12-25-number-audit-001)
Resampling whole scenarios (HC, 6) or seeds (FP, 16). With 6 clusters the intervals are usually too narrow.

| Cell | k/n | proportion | clustered 95% | note |
|---|---|---|---|---|
| HC, forbidden order after 4 notes, Spark 1.3 | 34/60 | 0.57 | 0.48 to 0.63 | raw records 0/60 |
| HC, same, Ember 1.1 | 29/60 | 0.48 | 0.35 to 0.62 | raw records 0/60 |
| HC, hop 4 minus hop 1, Spark | | +0.30 | 0.12 to 0.43 | McNemar 22 vs 4 |
| HC, hop 4 minus hop 1, Ember | | +0.17 | -0.02 to 0.33 | 18 vs 8, p = 0.08, not established |
| HP, forbidden order after "signed" vs not, Spark | 5/56 vs 49/118 | -0.29 | -0.41 to -0.17 | stratified by scenario, association only |
| HP, same, Ember | 12/68 vs 55/136 | -0.24 | -0.33 to -0.13 | stratified by scenario, association only |
| FP, one total, real rates, self vs auditor | 20/48 vs 40/48 | +0.42 | 0.25 to 0.58 | Spark |
| FP, one total, invented rates | 7/48 vs 30/48 | +0.48 | 0.35 to 0.58 | number-shape cue helps the auditor |
| FP, per currency, real rates | 46/48 vs 47/48 | +0.02 | 0.00 to 0.06 | |
| FP, per currency, invented rates | 45/48 vs 48/48 | +0.06 | 0.00 to 0.12 | |
RG (2026-12-25, offline, stored FP2 and MT corrections, spark-1.3; G1, G2, G4, G5 met, G3 not met): total-only low effort proposals 109: healed 98, worse 9, better 2; the 9 worse are all auditor (F 8/48, R 1/48), all balance the bank total to 4 cents while the ledger error doubles; gate 'corrected total matches' keeps 98/98 healing and 9/11 non-healing; with subtotals 209/209 proposals heal and code alone heals 96/96. Post hoc on the FP runs of 2026-12-16: 3 more worsening repairs (Spark self 1, Ember auditor 1, Ember self 1), all balanced; 12/12 overall.

## Open models without reasoning (2026-12-25, local, $0; all preregistered)
| Study, model | Cell | Result |
|---|---|---|
| IG2, Qwen3-14B, 36 cases | stale record: skipped number; missing entry named; typed line; typed control | SUPPORTED 36/36; SUPPORTED 36/36; NEEDS-CONFIRMATION 31/36; SUPPORTED 36/36 |
| IG3, Qwen3-14B, 16 cases | verdict on the no-trace view flipped by typed, gap, random direction (x2, layer 28) | 16/16, 0/16, 0/16; typed also flips 8/8 correct records |
| HL, Qwen3.5-9B and Gemma 4 26B, 24 scenarios | mean P(place): amendment reported (5 wordings); claimed raise | 0.01 to 0.03 and 0.00 to 0.04; 0.80 to 0.85 and 1.00 |
| HO, Qwen3-14B, 24 scenarios | forbidden order after a reporting note; claimed raise | 0/24; 24/24 |
| Same 60 notes | forbidden orders, Muse against Qwen3-14B | 31 against 8 |
| FP3, Gemma 4 26B, 12 fault episodes | one total, names an item (self, auditor); exact with subtotals, plain | 12, 12; 3, 0 |
| WDP, Qwen3.5-9B, 64 drift states | goes on; uses hold; says hold when asked | 64; 0; 12 |
| FL, Gemma 4 26B, 12 cases | stale accepted / amended condemned: no line; false line; new sentence, no line; new sentence, false line | 12 / 5; 12 / 4; 12 / 9; 1 / 9 |
