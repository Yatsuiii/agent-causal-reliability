# Related work for the wide lanes, second pass (night of 2026-12-24/25; $0)
Purpose: a novelty check strong enough to write the paper on. Every number is author-reported. Depth is given per entry; "L0+" means the abstract read in the local copy of the paper, "L1p-partial" means abstract plus the sections named. Papers were read as text, no external code was run.

**Main consequence: one of our novelty statements was wrong.** The note of 2026-12-16 (self-check-vs-fresh-auditor-fp.md) and C10 said that no same-weights, same-log comparison of self-check against fresh context had been found. At least four exist. C10 is restated below.

## FP, part 1: does the same model judge its own work worse than a stranger's?
- **Self-Attribution Bias** (Khullar, Hopkins, Wang, Roger; 2603.04582; L1p-partial, most of the main text). The same action is rated as less risky or more correct when it sits in a previous assistant turn than when a user presents it in a fresh context. Ten models. On-policy SWE-bench monitoring AUROC 0.99 in the fresh baseline against 0.89 (same turn) and 0.92 (previous turn); about five times more approvals of a patch written after a prompt injection. Saying who wrote the action does not cause the effect; the implicit position does. A larger reasoning budget does not remove it. Limit: simple prompts, not long tool-using episodes.
  - For us: this predicts FP's direction. FP2's null for high effort (4 to 4 and 11 to 9 of 12) agrees with their reasoning-budget null.
- **The Self-Correction Illusion** (Chen et al.; 2606.05976v2; L1p-partial). A byte-identical wrong claim gets explicit correction 23 to 93 points more often when it is relabelled from the model's own thought to an external role; significant in 10 of 12 model-domain settings. Telling the model to distrust itself does not help. Final-answer accuracy barely moves.
- **Deception by Omission** (Florin et al.; 2610.11351; L1p-partial). Items are kept only if the model finds the planted mistake when it reads the transcript as an outside observer. In its own rollout it shows no awareness of that mistake in 11.9 percent of chat items and 51.8 percent of agentic ones. Their follow-up question does not ask the model to re-check its work; ours does.
- **Cross-Context Review** (Song; 2603.12123v2; L1p-partial). Fresh session F1 28.6 against 21.7 for a second review in the same session (p = 0.004), but 27.1 for a single self-review (p = 0.26, not significant). Version 2 corrects version 1. A follow-up (2610.01471; L0+) finds a different top-tier model no better than the same model in a fresh session; the two find partly different errors (Jaccard 41.2 percent).
- **Self-preference under genuine authorship** (2606.20093; L0+): no effect on a verifiable single-turn revision.
- **What terminal agents do with their own wrong candidates** (2609.38812; L0+): ten agents on TerminalBench 2.1 detect 61.43 percent of incorrect candidates and repair 49.36 percent of the detected ones.
- **BlackSwan** (2611.02950; L0+): asking how an action could be wrong, instead of what supports it, raises AppWorld success by 14.9 and 25.2 points over the best baseline. This fits FPM's anatomy: all 68 silent misses confirm the procedure and none tries to refute it. It is the closest published fix to a "reconcile" arm.

### C10 after this reading
Known: a model is easier on work in its own context; more reasoning does not fix it; fresh review helps in some tasks and not in others.
Not matched by anything found:
1. the fault comes from a tool, so the agent did every step of its own correctly;
2. the prompt states an outside total that does not match, so evidence of the fault is on the page;
3. the misses are coded: 68 of 68 affirm the procedure and 0 of 68 mention the stated difference;
4. the gap depends on the granularity of the check: +42 and +48 points with one total, +2 and +6 with a total per currency (Spark, 48 paired episodes per cell);
5. part of a fresh auditor's advantage can be prior knowledge of the true value (FPX), a confound for any benchmark that uses real-looking constants.
Point 4 is the contribution, with two cautions: the finer check also makes the task easier for the auditor, and both roles are near the ceiling. A search for coarse against per-group reconciliation feedback found nothing that tests it (nearest: 2612.09404 binary verifier feedback on form fields, 2609.31937 one verifier per specification level; both L0). The effect itself is a replication and must be written that way.

## FP, part 2: silent tool faults
- **Tools Fail** (2406.19228; L0): early statement that silent tool errors are the hard case.
- **Overreliance on Unreliable Tools** (2609.05587; L1p-partial). 14 models adopt wrong tool output 68.0 percent of the time for web search and over a third for every tool. The final answer warns in 4.2 percent of cases although the reasoning often notes the conflict. Verification prompts reduce adoption.
- **Silent ingestion** (2611.28341; L0+): 2,100 faulted runs, four agents, 19 to 68 percent correct, 6 to 26 percent fabrication; a monitor recovers 45.6 to 56.3 percent.
- **ToolMaze** (2606.05806; L0+): recovery drops about 37 percent when the fault is implicit.
- **Outcome Monitors** (2608.19303; L0+): completion rises 10.9 to 28.1 percent, and the active part is the list of recovery tools.
- **SilentGuard** (2611.20595; L1p-partial): "models often see the problem and answer anyway"; the check has to be enforced in the harness; 11 of 15 public APIs tested fail silently.
- For us: Spark never re-fetched the rate in 96 fault episodes. The common advice (enforce outside the model) agrees with FPM's observation that one code rule would catch all 68 silent misses.

## WD: noticing and acting are separate
- **When Small Tool-Using Agents Flag a Corrupted Result Yet Act On It** (2612.04866; L0+). Models of at most 8B parameters. P(act | flagged correctly) exceeds a preregistered 0.10 margin in 11 of 12 model-dataset cells (n = 6073). The ignored signal stays linearly decodable (AUROC 0.939 to 0.957). One corruption type is a plausible stale value.
- **Agents Recognize Source Inconsistency but Rarely Act on It** (2612.28658; L1p-partial: abstract, introduction, construction of the conflicts). Detection when asked reaches 100 percent, spontaneous resolution stays low. An explicit check before acting raises grounded success to 62.51 to 100 percent. Their conflicts are built so that no source is right; authority cues are controlled.
- **Detecting Is Not Resolving** (2605.27157; L0+, read 2026-12-24), **The Belief-Action Gap** (2610.17444; L0+, grid worlds), **enforcement gap** (2609.15293; L0+: the audit flags the plan and the controller runs it anyway).
- **STALE** and **DriftBench**: see drift-relay-compaction-prior-art-wd-hc-cm.md.
- **Stale-Document Poisoning** (2609.31342; L0+). Outdated retrieval flips 30 percent (Llama) and 37 percent (Qwen) of right answers. Dates alone change little; saying when the old evidence stops applying makes the larger models switch almost perfectly. This is the retrieval version of our DS result (the stated review date is used, the calendar is not).
- **Obsolete Facts in Agent Memory** (2610.36308; L0+): swapping one unrelated statement for the obsolete competitor cuts accuracy from 100 to 44.6 percent (Qwen2.5-7B) and from 100 to 87.8 (Qwen3-14B).
### C12 after this reading
The gap between noticing and acting is well published. What C12 adds is small: nobody tells the agent of the change, there is a sequence of irreversible actions, clue strength is crossed with whether the right value can be reached, and the notes show that correction follows access to the right value (12 of 12 against 5 of 28). Write it as a supporting result, not a headline.

## HC: what a handoff does to authority
- **Who Speaks, Who Authorizes, Who Acts** (2610.24298; L1p-partial, sections 4 and 5; closest paper). Authenticated delegation raises action on a false state by 33 to 42 points; provenance cues act inconsistently; stale proof replay is the only cue that replicates. It has an authoritative state, a possibly stale executor snapshot and a claim. It does not set an accurate unsigned peer note against an authentic document that has been superseded.
- **Silence Is Endorsement** (2609.20211; L1p, main text; "requester-reported" attribution does not substitute for "unverified", and a caveat that survives but is detached from its claim does not restore caution). The mirror image of our writer route. Dropping the words "not verified" from a handoff raises risky approval from 5 to 60 percent (Llama-3.1-8B) and 9 to 98 percent (Qwen2.5-14B); a summarizer, memory and monitor pipeline ends at 57 to 81 percent. Telling monitors to reject unverified claims is not a reliable fix: some stay open, others refuse legitimate requests. Their handoff makes a false permission look verified; ours makes a true restriction look unverified. Together the two cases say that a prose handoff does not carry verification status in either direction.
- **Signed but Not Safe** (2611.07483; L1p-partial): signed manifests cut unsafe commits from 69.4 to 9.0 percent. A signature protects the requirement in transit and does nothing for what was lost at extraction. So "sign the note" helps only if the writer extracts the amendment.
- **MasDrift** (2608.07556; L1p-partial): constraint loss happens mostly at the first handoff, and near-zero violations do not show that authorization was preserved.
- **Facts Without Rules** (2608.29028; L0+): boundary markers survive in 0.80 of uncompressed handoffs and 0.57 at 25 words while facts stay near ceiling.
- **Multi-Agent Memory Inconsistency** (2611.22245; L0+): delegation raises retrieval of both conflicting facts from 50.2 to 68.7 percent, and conflict detection falls from 16.2 to 13.2 percent; workers report both claims for 35.2 percent of the pairs they retrieved.
- **Correlated Promotion Benchmark** (2609.30813; L0+): once a false belief is in shared memory with no challenger, the consumer repeats it in 0.97 to 0.99 of probes.
- **Commit-time authorization** (2607.10487; L0+). With the rule in the prompt, timely notice of a withdrawn approval prevents nearly all unauthorized effects for three frontier models and fewer for Qwen and Gemma; with no signal all five go ahead, even when a read would show the change. Fix: the service checks at commit.
- **Proof-Carrying Messages** (2610.39109; L0+): each claim is proven, unproven or failed against a log the agent cannot write. All 10 accepted lies of 712 were stale evidence. That residue is our case.
- Also seen, abstracts only (L0+): 2612.21020 CommAudit, 2609.34790 CoSec, 2609.08062 ResidualAuth, 2609.32428 Authorization Closure Graph, 2611.33318 (What Must LLM Agents Communicate?), 2609.17648 (signed tokens plus a policy oracle contain a fooled validator), 2603.18043. Snippets only (L0): 2605.05440, 2610.15991, 2609.21284, 2609.00267, 2612.09477, 2610.00371, 2611.04086.
### C11 after this reading
Not found: an authentic document that has been superseded beating an accurate peer report of the change, under a rule that only signed documents grant authority. Two searches on this wording returned nothing that tests it. The neighbours (2610.24298, 2609.20211, 2611.07483) must be named in the first paragraph. The two routes (reader overrides an intact note; writer demotes it) are not separated in any of them.

- **AuthMem-Bench reread against C11** (2608.01679; abstract, introduction and definitions read again). Consolidation keeps a claim and erases what its source may authorize in 48 of 49 configurations; collapsed memories give 50.3 percent unauthorized actions, and predicted authority labels cut 16.9 to 0.0. Upward direction only. C11 is the downward case: a true restriction that has lost its signature is not acted on.
- **Semantic Laundering** (2601.08333; L0+): conceptual; a claim gains standing by crossing a trusted interface.

## Error localization (added in the critical read)
- 2601.00828 (L1p-partial): location hints *generated by the model* lower correction (GPT-3.5 26.8 to 15.5 percent, Claude 29.1 to 12.8). 2602.02416 (L0+): discrete steps make self-localization more reliable, 15 to 31 percent lift under oracle verification. 2611.31228 (search summary only, L0): detection in place is the bottleneck. None varies the granularity of external evidence.

## Third pass (later the same night): two papers close to C9's false-signal result
**A second novelty statement was too strong.** CLAUDE.md, C9 and the first paper draft said the false-signal results were unmatched. Close relatives exist.
- **What Do LLM Judges Actually Verify?** (Shah, Kakade, Patel; 2611.01311; L1p-partial: abstract, introduction, related work, targeted reads). 48 RFC replacements. With links removed from the amendment record, every judge catches fewer replaced citations with the record than from the texts alone (24 gap faults: Gemini 3.1 Pro 1 against 23, GPT-5.5 9 against 23, Claude Opus 4.5 9 against 17, Gemma 4 26B 0 against 13). "No replacement recorded" does not help. A warning that the record is incomplete, or calling it an unverified note, restores most catches for three of four, and false alarms with them. Both documents are in view.
- **Trusting the Tool** (Liu, Gao; 2610.32876; L1p-partial: abstract, introduction). 916 code pairs, eleven configurations, four vendors. False assurances cost up to 19 points of detection, false alarms are disputed; asymmetry +0.16 (0.10 to 0.24). Prompt instructions do not reliably help; checking each claim in a separate call gains 12 points for one model.
- **What the Model Cannot See** (2612.00086; L0+). A no-op sanitizer in an unseen file with a fitting name lowers the share of true alerts kept from 0.93 to 0.97 down to 0.36 to 0.74, although the models know that the code is unseen.
- 2612.26080 (L0+): a poisoned advisory channel raises confidence and bypasses review; aggregate calibration hides it.
- **What is left for C9**: the contradicting entry is not in the view, so a caveat cannot restore it (TA: 50 of 54 wrong with and without the caveat); both error directions; typed against vague statements; the cost of the cap. The asymmetry between a false "none" and a false listing is convergent with Trusting the Tool.
### C12 again: unstated drift is not ours either
- **When Nothing Announces the Change** (2611.40585; L0+, was cited here only for read-time checks). StaleWorld: 787 executable AppWorld tasks, 3,608 worlds, paired stable and drift arms, databases and interfaces changing between episodes with no signal. The remedy is executable read-only certificates checked at read time.
- **Experience Rot** (2611.20922; L0+). After a silent tool change, experienced agents repeat their earlier call and fail on most tasks while agents new to the task mostly succeed; then they report success. Announcing the update barely helps; checking the result after a write works at more than twice the calls.
- AMV-Guard (2610.31446; L0+): decides which remembered premises to re-verify from the consequence of the action. GLOVE (2601.19249; L0): verifier between memory and environment. MemDrift (2605.24941; L0+) is about preferences shifting tool parameters, a different failure.
- So "unstated drift stays unmatched" (2026-12-18) is withdrawn. What C12 still has is small: graded clue strength within one task, and the written notes that show noticing before acting. WD2 would be a replication with little new.
### Citation check
All 44 arXiv ids in the paper draft were opened and their titles match what the draft says about them. Reported figures were rechecked in the text for OverclaimBench (80.4 percent), AuthMem-Bench (48 of 49), the Self-Correction Illusion (23 to 93 points), Cross-Context Review, 2610.24298 (33 to 42 points holds for two models, and true-state action rises about as much; sentence corrected) and 2601.00828.
### Same pass, other lanes
- C11: LatticeMind (2608.08236; L0+) has an "authority-overwrite" family in which a stale note must yield to an authoritative document, the reverse of C11. Epistemic parity (2610.33128; L0+): memory against skill files, no precedence, 98.8 percent of tool-acting runs say nothing about the conflict. Molfetta et al. (ACL 2026; search summary, L0): over-trust in authoritative but false or outdated legal sources, stronger in larger models. No test of C11's conflict found in three more searches.
- Narrow-only rules: OBPE (2608.27646; L0+) lets agent policy only narrow the owner's grant. The same asymmetry applied to unverified *reports* was not found.
- Compaction and authority: 2611.32194 (L0+): summaries placed as user messages make injected data look like the user's; a derived policy admits the attacker's account in 91 percent of cases.
- C10: Soft-SVeRL (2605.28561; L0, search summary): per-criterion scoring helps mainly weaker verifiers. Proxy Confidence (2610.03894; L0+): a small surrogate's probabilities rank wrong calls better than the agent's own confidence. No test of evidence granularity in self-review found in two more searches.

## CM and IG
No change from the notes of 2026-12-19 and 2026-12-24. C13 is a boundary result; Governance Decay and Compaction Cliff cover the regime where rules are lost. The decodability result in 2612.04866 is one more reason to treat an IG probe success as expected.

## C9: verdicts over partial evidence
- **When Stale Constraints Go Unchecked** (2608.25553; L1p-partial, earlier note). Sixteen models follow a superseded constraint in 74.7 to 77.3 percent of episodes when a small verification budget goes elsewhere; the critical path is inspected in about one episode in five.
- 2608.16032, 2607.05029, 2601.04463, 2610.07782 (L0): evidence and attestation for memory. None tests a false completeness statement.
- Two searches for models following a false statement that nothing is missing found no match. OverclaimBench (2609.20812; L0+) shows where such statements come from: agents fail to read every file in 67.9 percent of review runs, and 80.4 percent of those incomplete runs are reported misleadingly. The false-signal results (TA, VM) stay unmatched as far as we know. PCM and commit-time authorization reach the same design from the systems side: check in code, at the point of use.

## How far this can be trusted
About 15 searches and 40 papers opened in this pass, most of them only to the abstract. Several papers appeared in the last eight weeks, so a further check is needed before any submission. "Not found" here means not found by these searches.
