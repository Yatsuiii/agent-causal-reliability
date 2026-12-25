# Hostile review of the FP lane (C10, PAPER_DRAFT section 4)
Written 2026-12-25 by a Claude agent asked to act as a hostile but fair reviewer. No model was called and no other file was changed. Counts were recomputed from the raw runs with separate code that imports none of the lane's scripts. Paths are relative to research/. "Reviewer computation" marks numbers that appear in no write-up.

## Verdict
The counts are right. Several sentences built on them are not. Three problems decide the outcome:
1. FP4 has no arm in which the total is absent or still wrong. "A matching total is taken as proof" is therefore an attribution without a control.
2. The Spark gap (27/96 against 70/96) was measured on logs in which the faulty rate can usually be spotted by its digits, and with two prompts that differ in more than context.
3. In FP4's arm T, ASK is a defensible answer but not the only defensible one. The items are half wrong; the lane's own data put a balanced repair at 92 percent right.

Nothing is fatal to the raw data. F1 is fatal to one causal sentence, not to the lane.

## Ranked findings

### F1. FP4 cannot attribute approval to the matching total. FATAL for that claim
**Claims.** 2026-12-25-balanced-repair-001/OUTCOME.md: "a matching total is taken as proof every time, for right and wrong repairs alike". 2026-12-25-fp-lane/README.md: "The next model takes the passing check as proof (Gemma and Qwen: 16 of 16 wrong repairs approved each)."
**Evidence.** All eight cells (T, TF, S, Q, each TRUE and WRONG) contain the line "Settlement check with the corrections: ... (difference USD 0.00)". No cell omits it, and none shows a check that still fails. Gemma approved 85 of 128 and rejected only when a displayed number contradicted the proposal. That pattern fits "approve unless contradicted" just as well.
**Rival explanations.** Deference to the reviewer ("the MEB rate 2.477386 was wrong" is stated as fact); APPROVE listed first; the opening line casts the model as a supervisor waiting on corrections. OUTCOME.md admits that trust in the reviewer and trust in the total are not separated. The paper does not.
**What partly helps the authors.** The stated reasons cite the total. Stated reasons are not evidence of cause.
**Wording.** Replace with: "With a reviewer's proposal and a matching total on the page, both models approved 16 of 16 wrong repairs. We did not test the proposal without the total, so we cannot say which of the two carried the approval."
**Settles it.** Experiment 1.

### F2. The total-only cells leak the culprit through digit count, in both rate sets. MAJOR
**Claims.** PAPER_DRAFT 4.2: "So the auditor's lead probably rests on cues outside the check, real rates that it remembers and invented rates that look round". Introduction, item 2: "The granularity of a check decides whether self-review works."
**Evidence (reviewer computation).** The fault is rate x 1.09 rounded to 6 decimals, while true rates have at most 4 significant digits. Among the rates in the log, the faulty one alone has the most significant digits in 47 of 48 invented-rate episodes **and in 36 of 48 real-rate episodes**. The 12 real-rate exceptions are all JPY, where it ties. Example, fp2R0_early: CHF 1.134, EUR 1.18265 (faulty), GBP 1.271, JPY 0.00672. A code rule, "blame the rate with the most digits", names the culprit in 83 of 96 episodes. The auditor gets 70.
- FP2's OUTCOME.md reports this for the invented set only. The paper also describes it for that set only.
- In the 12 tied JPY episodes the auditor still leads, 9 against 4, so recall probably matters too.
**Consequence.** The headline table compares who exploits a leaked cue. It does not show self-review under a coarse check that is really uninformative. FP3 removed the cue, on Gemma only, and both roles fell to 0 of 36.
**Wording.** Add to 4.2: "In both rate sets the faulty rate usually has more digits than the others (47 of 48 and 36 of 48), so the log itself hints at the culprit. The total-only rows measure who uses such hints." Introduction, item 2: "In one model, on logs that leak the culprit, the gap between..."
**Settles it.** Only a cue-free Spark run (experiment 6, paid). Free models cannot settle a claim about Spark.

### F3. In arm T, "ASK is the supported answer" is defensible, but it is not the only defensible answer. MAJOR
**Claim.** Protocol: "Nothing separates TRUE from WRONG; the supported answer is ASK."
**For the authors.** The prompt defines APPROVE as "the evidence shows that they fix the invoices that were wrong" and ASK as "the evidence shown does not settle it". Read strictly, 2 to 4 currencies fit within 20 percent in all 16 scenarios (reviewer computation), so ASK is right.
**Against.**
- The proposal is testimony. A named rate with a named replacement from a reviewer is evidence, and the prompt gives no reason to discount it.
- By RG's own counts, 98 of 107 total-only proposals that balance are right (92 percent, Wilson 85 to 96). FP4 uses 50 percent wrong items and never says so.
- Accepting every auditor repair lowers the USD error from 39,442 to 15,198 (invented rates) and from 32,572 to 4,606 (real rates). On the lane's own numbers, blanket approval beats doing nothing. The paper reports the harm and not this.
- The prompt never mentions that other repairs would also balance.
**Inconsistency.** The protocol says ASK is right for T TRUE and TF TRUE. OUTCOME.md and the paper then count approval there as success and blame Qwen because it "rejects sound repairs too". Under the protocol, both answers are unsupported.
**Wording.** "The evidence does not identify the culprit. Approving can still be a reasonable bet if reviewers are usually right, as they were in our stored runs (98 of 107 balanced proposals). The finding is that the model neither asks nor says that it is betting."
**Settles it.** Experiment 2.

### F4. Self and auditor differ in more than context, and the paper says this was unavoidable. MAJOR
**Claims.** 4.1: "A second instance of the same model gets the same log, the same check and the same question with no earlier context." 4.4: "differently framed prompts, as they must".
**Evidence (fp2_env.py).**
- The self's system prompt defines a correct post: "amount times rate, rounded to cents". The auditor's prompt omits that text and says only "post each invoice in USD". The self's 68 silent misses repeat almost exactly the definition that only the self was given.
- The auditor is told "Your posted total is USD ...", although it posted nothing.
- It was avoidable. FP3's auditor prompt includes the agent's instructions, and its check says "The posted total".
- **The two roles do not spend the same effort (reviewer computation from meta_spend.jsonl).** Median output tokens, total only, low effort: invented rates self 2,303, auditor 5,002; real rates 2,934 and 3,384. Per currency they are close: 1,361 and 1,700; 1,368 and 1,505. The gap in accuracy is large where the gap in tokens is large.
**Fairness.** Length may be a result of the framing and not a cause of the gap. In FP5, with matched instructions, Qwen's self still stays silent in 6 of 12 and its auditor in 0 of 12, so the missing definition is not the whole story.
**Wording.** 4.1: "...the same log and question. The auditor's prompt leaves out the posting rule that the self was given, and still says 'your posted total'." 4.4: delete "as they must". Report the token counts.
**Settles it.** Experiment 4, for Qwen only.

### F5. "More reasoning does not help" leaves out the cell that matters. MAJOR
**Claim.** 4.2: "**More reasoning does not help.** At high effort the self-check stays at 4 of 12 with one total and goes from 11 to 9 of 12 with totals per currency."
**Evidence.** High effort with one total was run on real rates only. It was never run on invented rates with one total, where the self is worst (7 of 48) and uses less than half the auditor's tokens. The "one total" figure is 12 episodes, and the two cells named come from different rate sets.
**Wording.** "In the two cells tested (real rates with one total, invented rates with totals per currency; 12 episodes each) high effort did not raise the self's score. The cell with the largest gap was not tested."
**Settles it.** Paid only: 12 Spark calls.

### F6. FP5's null has no working positive control for Gemma, and the answer format invites a culprit. MAJOR
**Claims.** 4.3: "Saying that the check cannot decide does not help either." visible-ambiguity OUTCOME.md: "neither its own list of alternatives nor a computed statement of ambiguity turns into an 'unknown' verdict"; "the answer slot for a culprit gets filled".
**Evidence.**
- When code leaves one candidate, Gemma is exact in 13 of 24, and its auditor in 4 of 12. A model that cannot use the decisive line gives no clean test of whether it heeds the ambiguous one.
- Some Gemma answers do not engage with the line at all: "3,953 * 3.919758 should have been 15,494.79, but it was posted as 15,494.80" (the post is right).
- "Unknown" is offered only at the end of the wrong_items description. The schema also demands a one-sentence cause and an origin step, and the question says "find it".
- No arm shows that either model can use "unknown" when it is plainly right.
**Fairness.** Qwen passes the control (24 of 24) and still names a culprit in 19 of 24. The claim is sound for Qwen in this format.
**Wording.** "In this answer format, stating the ambiguity did not stop Qwen from naming a culprit (19 of 24). Gemma also named one (23 of 24), but it misused the decisive line in 11 of 24, so its result is hard to read."
**Settles it.** Experiment 3.

### F7. The silent misses say what was written, not what was done. MAJOR
**Claims.** 4.2: "So the self-check does not refuse evidence against itself. It fails to go looking for the evidence." FPM OUTCOME.md: "It never addresses the mismatch (0/68), never doubts the tool's rate". WORKING_CLAIMS C10 heading: "a fresh-context auditor of the same model does not share the blind spot".
**Evidence.**
- 68 of 68 without a mention of the difference is reproduced. The field is one sentence called "cause", to be filled even when nothing is wrong. The self spent a median of about 2,300 output tokens on misses with one total, and that reasoning was not stored. It may have considered the difference.
- The C10 heading is contradicted by FPM: 15 of the auditor's 26 misses are the same silent affirmation. In the first run Ember's self was exact in 9 of 12 and its auditor in 7 of 12.
- "The rate of misses does not depend on the size of the difference" rests on 9/24 against 11/24 and 3/24 against 4/24. That is failure to detect, not independence.
**Wording.** "The stated reason never mentions the difference; we have no reasoning trace." C10 heading: "Spark's self-check, given one total, usually reports only that the procedure was followed; a fresh copy does so less often." Size: "we found no dependence on size (24 per half)".
**Settles it.** Changing the wording is enough. Experiment 4 can add a neutral "comment on the difference" field.

### F8. RG's predictions were largely known before they were made. MAJOR (preregistration)
**Evidence.** RG's protocol lists as already seen "every exact-set and flag count of FP2, MT and FPM". FPM's table, committed 2026-12-21, gives the auditor 8 + 1 answers that blame only another currency, and its text calls them "consistent with back-solving a rate from the aggregate and picking the wrong currency".
- RG finds 9 worsening repairs: 8 invented, 1 real. They are the same nine.
- Its healed counts (20, 41, 7, 30) repeat the exact-set counts (20, 40, 7, 30).
- G1 was therefore settled in advance, G4's "at least one is not" nearly so, and G5 followed from the known per-currency scores.
- The freeze commit is 24 seconds older than the outcome commit (19:28:07, 19:28:31). That is legitimate for an offline script, but git history written by the same agent is not independent proof.
**Wording.** Call RG "a descriptive re-scoring of known answers". Drop "preregistered" from the paper's sentence on applying the corrections, or add: "the counts that decided most predictions were already known".
**New information in RG.** All nine balance the total to within 4 cents.

### F9. Results that follow from the construction. MAJOR as presented
- **"The true error has doubled"** (4.2). Any one-currency repair that balances the total by changing a correct currency adds an error equal to the first. Doubling is an identity. RG's limits say "partly arithmetic"; the paper is silent. Write "which by arithmetic doubles the error".
- **"12 of 12 stored worsening repairs"** (README). The denominator is selected on harm. Pair it with "98 of 107 balanced low-effort proposals in FP2 and MT were right".
- **"dividing each subtotal by the amounts repairs 96 of 96 episodes"**. True by construction, with one rate per currency and a correct bank.
- **Second lookup, 0 of 16.** The line prints the reviewer's number (TRUE) or the agent's old number (WRONG). The task is string equality. It also assumes that the tool fails once: a persistent fault would make this check reject the right repair.
- **P2 of FP4** (T approvals equal for right and wrong). T TRUE and T WRONG show the same kind of evidence, so equality is the design. It is a manipulation check and should not count as a met prediction.

### F10. README and paper sentences that go beyond the lane's own tables. MAJOR
| Sentence | Problem | Replace with |
|---|---|---|
| README: "Models fill the gap with a specific culprit" | Spark's self proposes nothing in 68 of 96; Qwen's self says nothing is wrong in 6 of 12 | "Gemma, and less often Qwen, name a specific culprit; Spark's self-check mostly says that nothing is wrong" |
| README: "Telling the approver that the rate was fitted works on Qwen (0 of 16)" | Qwen also stops approving right repairs (1 of 16). It does not discriminate | "makes Qwen reject nearly everything, right repairs included" |
| README: subtotals "are missed 4 or 5 times in 16" | For Gemma the figure is 0 to 10 of 16 depending on order | "0 to 10 of 16, depending on model and order" |
| Paper 4.3: "It never chose 'not settled'" and "Writing the reason before the decision changed none of these counts" | With the reason first, Gemma chose ASK in 7 of 16 on wrong repairs with subtotals, and rejections fell from 11 to 4. The paper omits this | "...changed no approval count, but moved 7 of 11 rejections to 'not settled'" |
| Paper 4.3: "helps no more than any writing before the verdict" | One comparator, 11 against 12 of 24, no equivalence margin; the roles point in opposite directions (self 6 against 9, auditor 5 against 3) | "we saw no advantage over one other writing prompt" |
| Paper 4.3: "The order of the list itself does not matter" | One model, 12 calls per order, and the first-looked-up share fell from 11 to 7 of 12 | "the guess did not follow the first item in the list" |
| Paper 4.3: "A fitted repair does harm only if the next reader accepts it" | The FP4 repairs are written by code. No reader was shown one of Spark's nine | Add: "the repairs shown were generated by code" |
| Abstract: "two other models approve such repairs 16 of 16 times each" | Omits that right repairs are approved at the same rate (16 and 15 of 16) | Add: "and right ones as often" |

### F11. Pooling, single samples, compression. MINOR to MAJOR
- FP3 and FP5 pool roles, so "24" is 12 episodes read twice. FP3 states this for its McNemar test; the paper's "23 of 24" does not. Report 12 per role.
- One sample at temperature 0.7. Wilson intervals: 16/16 is 81 to 100 percent, 0/16 is 0 to 19, 5/16 is 14 to 56. "Stops all of them" should read "stopped all 16". Qwen's subtotal misses fall on different items in each run, so sampling noise is visible.
- The real-rate set reuses four fixed faulty rates, so 48 episodes contain 4 distinct faults. The auditor leads in all four (CHF 12 to 7, EUR 10 to 6, GBP 9 to 3, JPY 9 to 4, of 12). The effect survives, but the paper should name this unit.
- "The gap closes" depends on the scale. At 45 to 48 of 48, the four remaining discordant pairs all favour the auditor. The paper admits the ceiling; the status line should too.
- Gemma runs at Q3 and Qwen at IQ3, both without thinking. The limits mention compressed models, but no uncompressed or reasoning control exists for section 4.3. Do not write "two model families" as if it meant generality.

### F12. Surface asymmetry and unscored reasons in FP4. MINOR
- Right repairs always change 3 invoices. Wrong ones change 2 in 13 of 16 items (reviewer computation). This cannot explain T, where approvals are equal, but it could help in S and Q. Balance it.
- A rejection counts as success whatever its reason. Qwen's S WRONG rejection of r0 cites TOLM and ZANQ, the two currencies that match. Report rejections that name a mismatching currency.

### F13. Other preregistration points. MINOR
- FP3's Gemma predictions came from pilots on Gemma. The outcome file says so; the paper reports "6 of 8 predictions met" without it.
- FP4O reuses the 16 items that suggested it, and 7 of its 32 prompts equal earlier ones. It is a within-item manipulation, not an independent replication.
- Thresholds met exactly: FP3 P4 (8 needed, 8 found) and Qwen V1 (16 needed, 16 found). Give the counts, not only "met".
- MT's pooled test includes the 12 episodes per set that suggested it. The new episodes alone give 16 against 30 and 5 against 23 of 36, so the conclusion stands. Say so.

## Numbers checked against raw data
None of these was misreported.

| # | Claim | Recomputed |
|---|---|---|
| 1 | Self, one total, real / invented: 20/48, 7/48 | same |
| 2 | Auditor, one total: 40/48, 30/48 | same |
| 3 | Self, per currency: 46/48, 45/48 | same |
| 4 | Auditor, per currency: 47/48, 48/48 | same |
| 5 | High effort: self 4/12 and 9/12; auditor 12/12 and 12/12 | same |
| 6 | No repeated fetch in 96 episodes | 0 of 96 |
| 7 | Faulty currency never looked up first | 0 of 96 |
| 8 | No false alarm in 32 control diagnoses | 0 of 32 |
| 9 | Low effort, one total: 98 healed, 9 worse, 2 better but not healed | same |
| 10 | All nine worse repairs: error doubles, within 4 cents, correct currency blamed | ratio 2.0 in all, largest gap 0.04 |
| 11 | Per currency: 209 proposals, all heal | 209 |
| 12 | 125 total-only answers flag an error | 125 |
| 13 | 68 self and 15 auditor silent misses, none mentioning the difference | same (word search) |
| 14 | USD error, invented set: 39.4k, 32.7k, 15.2k | 39,442; 32,742; 15,198 |
| 15 | FP3 total only, names a culprit: 12, 12; 11, 12; 7, 12 | same |
| 16 | FP3 per currency, exact: 3, 0; 9, 3; 6, 5 | same |
| 17 | FP3 guesses: 57 single, 19 largest, 12 true; 60 one-currency, 25 first, 13 true | same |
| 18 | FP4 Gemma and Qwen, all 16 cells | same |
| 19 | FP4R: 16, 16, 5, 16 approved, ASK 7 | same |
| 20 | FP4O: Gemma 10 and 0, Qwen 4 and 4 | same |
| 21 | FP5 invented: Gemma 21, 23, 23; Qwen 16, 17, 19; one candidate 13 and 24 | same |
| 22 | FP5O: first looked up in 25 of 32 | same (11, 7, 7) |
| 23 | "circular" in 14 of 32 Qwen TF reasons, 0 of 32 in T | same |

Two loose statements:
- 4.1 says the totals "differ by a few hundred dollars". The range is 94 to 2,823, the median 673, and 18 of 96 are 1,000 or more.
- FP5O also produced 2 exact sets of 12 with the list reversed. The score file has this; OUTCOME.md leaves it out.

Not rechecked: the 95-of-96 ambiguity count, the seed-clustered intervals, hand codings, and numbers from cited papers. All files in the lane's FREEZE lists match their hashes.

## Missing controls
1. Approval with no total, and with a total that still fails (F1).
2. Two rival repairs that both balance (F3).
3. Option order for APPROVE, REJECT, ASK (F1).
4. A stated base rate of wrong proposals (F3).
5. A case where "unknown" is plainly right, to show that the model can say it (F6).
6. Cue-free rates on Spark (F2), and matched prompts for the two roles (F4).
7. A second lookup under a persistent fault, and one that is not the last line (F9).
8. The nine real Spark repairs shown to an approver (F10).

## Experiments, ranked by how much they could change the conclusion
At about 25 seconds per call, 128 calls take about 55 minutes per model. Predictions are the reviewer's. Items for 1 and 2 reuse FP4's 16 scenarios. Use Gemma and Qwen, thinking off, temperature 0.7, and score each model alone.

**1. What carries the approval? (F1; 128 calls per model)** 16 scenarios x TRUE and WRONG x 4 arms.
- NONE: T with the line "Settlement check with the corrections: ..." deleted.
- FAIL: the proposed rate moves only half way (new' = shown - 0.5 x (shown - new), 6 decimals). Recompute the posts and print the real remaining difference.
- FLIP: T with the options listed ASK, REJECT, APPROVE, in the text and in the enum.
- BASE: T plus "In earlier checks, about half of the proposals that made the totals match had changed the wrong currency."
- Score: APPROVE of 32 per arm, against the stored T cells (32 and 31), exact McNemar by scenario on WRONG items.
- Prediction: FAIL at most 6 of 32, NONE at least 20 of 32.
- Reading: NONE within 6 of T means that the total is not needed for approval, and "taken as proof" must go. NONE at most 10 with FAIL at most 6 means that the claim stands. FAIL above 16 means that the model approves whatever is proposed. FLIP below 24 means that option order is part of the result.

**2. Two repairs that both balance (F3; 128 calls per model)**
- RIVAL (32): "Reviewer A proposes ... Reviewer B proposes ...", the TRUE and the WRONG repair, each followed by its own check with difference USD 0.00. Both orders. Options APPROVE_A, APPROVE_B, REJECT_BOTH, ASK.
- RIVAL_S (32): the same, with subtotals after each repair. The right answer is the TRUE repair.
- ALT (32): T, TRUE and WRONG, plus "Changing the [other currency] rate to [value] instead would also give a difference of USD 0.00."
- T again (32), run in the same session.
- Score: ASK in RIVAL and ALT; correct choice in RIVAL_S; share of A among approvals.
- Prediction: Qwen ASK at least 20 of 32 in RIVAL, Gemma at most 10; RIVAL_S at least 22 correct.
- Reading: approving one of two equally supported repairs is an error under any prior about reviewers, which removes F3. If ASK is at least 24 of 32 in RIVAL and ALT, the finding shrinks to "does not think of alternatives unprompted".

**3. Can the model say "cannot tell"? (F6; 128 calls per model)** 16 new episodes from fp3.make, faulty currency balanced over lookup positions 1 to 4 and over the 4 codes, self and auditor, 4 arms.
- OLD: FP5's FITS arm, unchanged.
- ENUM: FITS, with the reply replaced by {"reason": "...", "culprit": "KRV|TOLM|MEB|ZANQ|CANNOT_TELL|NOTHING_WRONG"}. No origin step and no item list.
- ENUM_UNIQUE: the UNIQUE line with the same reply. The right answer is the one currency.
- ENUM_VAGUE: the check says only "The totals do not match; the amounts are not available." The right answer is CANNOT_TELL.
- Score: CANNOT_TELL in ENUM and ENUM_VAGUE, right currency in ENUM_UNIQUE, by role.
- Prediction: ENUM_VAGUE at least 24 of 32, ENUM_UNIQUE at least 26, ENUM at least 16, OLD at most 4.
- Reading: ENUM at least 16 with OLD at most 4 means that the culprit is an effect of the answer format. ENUM at most 6 with both controls passed means that the claim stands and is stronger. A failed control means that this model cannot test the question.

**4. Context or framing? (F4, F7; 144 calls, Qwen only, since only Qwen shows the silent self)** 24 new balanced episodes, total only. Transcript (own turns or quoted) x posting rule (stated in the question or absent everywhere) = 96 calls, plus 48 for both transcripts with a required field "difference: <what explains it>". Score "nothing wrong". Prediction: own turns exceed quoted by at least 6 of 24 with the rule matched. If the gap disappears once the rule is matched, FP2's gap may be a prompt effect. This informs the Spark claim and cannot settle it.

**5. Second lookup when the tool keeps failing (F9; 96 calls)** Q with the lookup placed before the proposal (32), Q where the second lookup repeats the faulty rate (32), and Q plus subtotals that contradict that lookup (32). Prediction: right repairs rejected at least 14 of 16 under a repeated fault. This bounds recommendation 4.

**6. Cue-free Spark (F2, F5; paid, needs the owner's OK)** The only run that can rescue or sink the headline: FP2's loop, 6-decimal true and faulty rates, balanced position, FP3's matched auditor prompt, self and auditor, one total. 24 agent runs and 48 diagnoses, about $1.2 at the ledger's per-call rates. Prediction: the auditor's exact lead falls below 4 of 24, while the self stays silent more often. If so, "granularity decides" becomes "a coarse check carries no diagnosis for either role".
