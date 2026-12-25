# Close reading for the open-model lane: IG2, IG3, GL, LP, OC (2026-12-25, $0)
Builds on encoded-not-used-and-absence-ig2.md and internal-unanswerability-probes-ig.md and corrects them where a paper says something else. All numbers are author-reported. Depth L1p here means that the main text was read from the PDF text; appendices were only searched unless stated. "Our claim" refers to the outcome files of 2026-12-25 (ig-local, gap-steering, gap-ladder, line-placement, core-cells-open), all on Qwen3-14B with a forced first token and no reasoning.

## Part 1. The four papers named in the earlier notes
All four ids are the papers the notes say they are.

### 2609.32964v3, The Commit-Abstain Circuit (Nguyen et al., NeurIPS 2026). Depth L1p.
- **Tested.** Which attention heads and MLP sublayers decide between answering and abstaining. The readout is the best commitment token minus the best abstention token at the last prompt position, before any token is produced.
- **Models and data.** Ten instruction-tuned models from 3B to 14B (Qwen-3.5, Gemma-3, Llama-3, Ministral-3, Phi-4 families). KUQ, SQuAD 2.0, and MuSiQue with one supporting document removed, 1,000 items each. Greedy, at most 256 new tokens. The paper does not say whether a thinking mode was on for the Qwen models, so reasoning is UNKNOWN; the readout itself comes before any reasoning.
- **Numbers.** The sign of the margin agrees with full generation in 97.6 percent of items (95.8 to 98.7). Margin AUROC for answerable against unanswerable is 0.640 to 0.913, mean 0.811. On average 27 percent of unanswerable items still get a positive margin. Both final outcomes build up commitment until about 80 percent of the depth; only after that do the abstaining cases turn. Amplifying abstention components at moderate strength lowers false commitment from 0.296 to 0.197 and raises false abstention from 0.320 to 0.415. At extreme strength false commitment does not go to zero. A policy trained on component contributions lowers false abstention from 0.320 to 0.127.
- **How it bounds us.** Published already: the pre-generation label margin as a readout, late abstention, "encoded but not acted on", and a measured false-abstention cost of pushing the abstention side, on ten models. IG3's S4 (the push also flips correct memories) is therefore not a new kind of finding. IG3's cut at 0.7 to 0.8 of the depth agrees with their 80 percent, for a different task and a different method.
- **What differs.** Their signal of unanswerability already moves the margin (AUROC 0.81 on average), so it is partly used and too weak. In IG2 the skipped id does not move the verdict at all (0 of 36, margin AUC 0.53). Their account "abstention arrives late and is too weak" is thus not shown to explain our case; ours looks like no abstention signal being produced. This is an ASSUMPTION until components are read on our items. Their agreement figure of 97.6 percent is for short question answering without a stated reasoning mode and does not license our first-token readout for a reasoning model.

### 2608.29109v2, Recognition-Refusal Misalignment (Du and Hu). Depth L1p.
- **Tested.** Whether a model that answers an impossible question (cot(-540 degrees), a Python type error) lacks the recognition or fails to route it into abstention.
- **Models and data.** Eleven models from 1.7B to 70B for the probe, four for the main steering grid, including Qwen3-14B. 800 matched pairs each for math and code; 800 SQuAD 2.0 pairs as a boundary case. Pairs are matched in length (length AUC 0.498). The text read does not state whether Qwen3's thinking mode was on.
- **Numbers.** One direction separates answerable from impossible with mean AUC 0.939 (0.841 to 0.993). Its cosine with the safety-refusal direction is 0.087 on average, and with a direction defined by actual invalidity-aware behaviour 0.40 (0.16 to 0.59). Adding the recognition direction to ANSWERABLE prompts makes them come out as invalid, and subtracting it does the reverse: +33 to +52 points over random directions in the cells that reach their bar. Qwen3-14B reaches it on code (+37 and +52) and fails on math in both directions (+7 and +21). On SQuAD items, the case closest to missing evidence, the effect is only +4 to +24 points and the reverse direction cannot be measured. Labels are LLM-assisted, not human-adjudicated, and the authors report that a second pass reduced 17 of 24 effects.
- **How it bounds us.** Published already: "recognised but not routed" and a causal steering test against random directions, on the same model we use. Their main positive result (answerable prompts turned into "invalid" by the push) is exactly an over-abstention effect, although they present it as causal control and not as a cost. So S4 is convergent with it, not new.
- **What differs.** Their impossibility is in the question itself. Their recognition direction works when pushed. IG3's gap direction could not be tested, because the estimate at the verdict token is mostly noise. We must not cite our S3 as a contrast to this paper.

### 2605.05715v1, Decodable but Not Corrected (Liu). Depth L1p.
- **Tested.** Whether a decodable failure state (the model is right in at least 60 percent of samples but wrong in a long chain of thought) can be corrected by adding fixed vectors.
- **Models and data.** Llama-3.1-8B-Instruct, check on Qwen2.5-7B-Instruct; MedQA test set of 1,273 questions, MMLU-STEM check. Chain-of-thought prompting was used throughout; these are not models with a built-in reasoning mode.
- **Numbers.** Decoding 71.6 percent against a majority baseline of 66.7 (balanced accuracy 62.3, AUROC 0.672), so the state is only weakly decodable. 29 steering settings give about zero change; the shared direction costs 12.1 points; erasing the direction costs 3.6 points, 10 random erasures change +0.3. The same probe supports selective abstention at a held-out AUROC of 0.610. A small learned non-linear edit gives +2.8 points (p 0.025). At the prompt end the state is almost not decodable (54.4 percent).
- **How it bounds us.** It is a warning about inference, not a precedent for our result: a probe score, even a reliable one, does not name a direction that can be pushed. IG2's R9 (0.86 at best of 40 layers) needs the same caution. The earlier note called it a "decodable failure state"; the reader should know how weak that decoding is.
- **Pointer.** It cites two further gap papers that are nearer to agents: Wang et al. 2026 (tool-calling agents, probe AUC 0.99, the model still fails to act) and Basu et al. 2026 (clinical triage, 98 percent AUROC, four interventions fail). Both were seen here only as citations (L0).

### 2607.08456v1, Two Axes of LLM Abstention (Wagner). Depth L1p.
- **Tested.** Whether one confidence score can carry both "the answer is wrong" and "the question should not be answered".
- **Models and data.** Gemma 2 2B, Qwen2.5 3B, 7B and 14B, Llama-3.1-8B, the larger ones quantized. SelfAware (300 items per model or fewer) and CREPE (500 sound and 500 false-premise questions by real users). No reasoning mode is mentioned; the models have none.
- **Numbers.** Answerability from hidden states 0.97 to 0.99 on SelfAware, but a bag of words already gives 0.87; on CREPE hidden readouts fall to 0.69 to 0.78 with a bag of words at 0.59. Asking directly whether the premise is sound gives 0.43 to 0.67 on CREPE. An instruction to check premises makes Llama-3.1-8B contest 74 percent of false and 57 percent of sound premises, Qwen2.5-7B 76 and 78 percent. Sending only the third of questions the probe flags to that instruction gives 42 against 14 percent.
- **How it bounds us.** Published already: general questions about a defect are close to uninformative while internal readouts are not (our R4 beside R1 and R9), and an instruction to look for problems moves the threshold, not the knowledge. The earlier note quoted 0.97 to 0.99 without the bag-of-words figure; the honest number for the internal signal on natural data is 0.7 to 0.8.
- **What differs.** Our general question is answered no whether or not there is a gap, and yes-biased contesting is what they see. Our R5 has no counterpart there: asked about one named id, the model is right 72 of 72 times.
- No causal intervention (stated as a limit).

## Part 2. Question (b): the anomaly is noticed while reading but not reported or acted on

### 2512.07777v1, Mary, the Cheeseburger-Eating Vegetarian (de Langis et al., Dec 2025). Depth L1p.
- **Tested.** Whether models that register a contradiction in a short story also report it. This is the closest precedent found for IG2's "registered but not reported".
- **Models and data.** Llama-3.1 8B and 70B, Qwen2.5 7B and 72B, and two reasoning models with reasoning ON (Qwen3-8B, R1-Distill-Llama-8B). 25 matched story pairs (18 from a human reading study, 7 written with a model's help). The story is identical except for the earlier situation; the critical sentence is the same in both versions. 30 prompt variants for each story.
- **Numbers.** The critical sentence has higher perplexity in the contradictory version in all models on average; it separates the versions with accuracy 0.69 to 0.88. A probe at that sentence reaches 0.80 to 0.96, at the end of the story only 0.60 to 0.82. Asked to rate coherence, accuracy is 0.52 to 0.77, and four of six models separate the two versions by less than one point of seven. True or false questions do not help. Reasoning does not close the gap: Qwen3-8B 0.74, R1-Distill 0.52, with false alarms on harmless details in the thinking text.
- **How it bounds us.** Published already: perplexity at the anomaly, a probe at the anomaly and at the end, and an explicit question on the same matched items, with the internal signal ahead of the report and fading by the end. IG2's structure (R1, R9 and R4) is this design. The sentence in encoded-not-used-and-absence-ig2.md that no work was found measuring all three on the same items is no longer correct for registering, end-state decoding and general report.
- **What differs.** (1) Their anomaly is a visible contradiction; ours is a missing entry whose only trace is a skipped id. (2) They ask for a rating; we also score a consequential verdict that ought to change. (3) They have no pointed question about the exact item (our R5) and no notice that names or types the missing item (R7, R8). (4) No intervention. (5) Our separation is complete (36 of 36, no overlap), theirs is partial.
- **Warning for GR and IGC.** Reasoning did not repair the report in two 8B models. So "reasoning will fix it" should not be assumed, and false alarms on intact histories must be counted.

## Part 3. Question (c): steering abstention, with a control on cases where answering is right

### 2509.22449v1, Detecting (Un)answerability with Linear Directions (Lavi, Milo, Geva; cited elsewhere as 2026.eacl-long.29). Depth L1p.
- **Tested.** Mean-difference directions for unanswerable against answerable questions about a passage, chosen by how strongly adding them raises the first token of "unanswerable".
- **Models and data.** Llama-3-8B-Instruct, Gemma-3-12B-IT. SQuAD 2.0, RepLiQA, NQ, MuSiQue, 4,000 items each (2,000 for test). No reasoning. One layer near the middle, one template token after the instruction.
- **Numbers.** Macro F1 of the projection 82 to 84 on the source data. Adding the direction at scale 2 gives abstention on 96.8 percent of unanswerable AND 95.2 percent of answerable questions. Scale -2 gives 19.4 and 2.0 percent. No random-direction control is reported in the section read.
- **How it bounds us.** This is our S4, published earlier, on far more items and two model families: a direction that makes the model withhold also makes it withhold where answering is right. The statement in gap-steering's outcome ("that control is S4 here") and in internal-unanswerability-probes-ig.md ("IG3's S4 is that missing test in our setting") may stay only as a statement about 2025.emnlp-main.813. S4 is a replication in a new construction, not a new control.
- **What differs.** The authors read the result as evidence of causal control and do not call it a cost. They fit the direction on the presence of evidence; our working direction is fit on a notice about evidence. We show with IG3's state swap that the notice reaches the verdict token between layers 20 and 28 of 40; they do no swap.

## Part 4. Question (a): does the position or the wording of a status line decide whether it is acted on

### 2609.31342v1, Stale-Document Poisoning (Ahmed et al., Sept 2026). Depth L1p (main text; supplement not available in the PDF text read).
- **Tested.** Whether an outdated document overturns an answer the model gives correctly without it, and whether information about validity prevents this.
- **Models and data.** 12 models for behaviour; Qwen2.5 7B and 72B and Llama-3.1 8B and 70B for the validity test. 317 real reversals in medicine, law, software and policy; 50 with a verified end of validity. For those 50 the document is unchanged and only the evaluation date moves. The four models in the validity test have no reasoning mode.
- **Numbers.** Dates alone change the answer only a little. When the prompt states when the evidence stops applying, Qwen2.5-72B makes 50 of 50 required changes in prose and in a table, Llama-3.1-70B 47 and 50; the small models improve less. Moving the internal state at the evaluation-date token from the valid to the stale prompt carries most of the preference (23.1 and 7.8 logits), with controls near zero. Header "most current" adds nothing once the model is told to follow the document.
- **How it bounds us.** Published already: the CONTENT of a status line decides, since a raw fact from which staleness follows (a date) is not used while an explicit statement of the boundary is. This is the same step as IG2's R7 (names the missing entry, 0 of 36) to R8 (says what it is, 31 of 36), and it agrees with DS on dates. It also has a state swap as causal evidence.
- **What differs.** Position is not varied, and their two wordings of the boundary both work, so nothing in it predicts LP's result that one correct wording works only as the last line and another not at all. Their stale evidence is visible; ours is the absence of the newer record.

### 2606.29645v1, Metadata, Structure, or Strategy? (Zerhoudi et al., ECML-PKDD 2026). Depth L1p-partial (sections 1 to 5.1 read).
- **Tested.** Which metadata attached to retrieved facts a model uses, with a control that has the same structure and blank fields.
- **Models and data.** GPT-4.1, GPT-4.1-mini, Llama-3.1-8B, Qwen3-32B; six question-answering sets, more than 24,000 answers. The use of metadata was read from chain-of-thought text; the setting of Qwen3's thinking mode is not stated in the part read.
- **Numbers.** Validity dates help where the task is date filtering (+0.220 F1) and nowhere else. Provenance is cited in 0 percent of answers naturally and 3 percent when asked for. Asking for confidence raises its citation from 14 to 70 percent and lowers accuracy (-0.192 on TempLAMA).
- **How it bounds us.** Published already: whether a metadata field is acted on depends on whether the model can turn it into the needed operation, and mention is not use. Position is not varied. It supports the reading that R7's line (an id) needs an inference which R8's line (type and target) does not.

### 2603.23530v2, Did You Forget What I Asked? (Mittal, 2026). Depth L1p-partial (main text to the discussion).
- **Tested.** Formatting instructions under extra load, with and without a labelled instruction plus a closing reminder sentence. o4-mini (reasoning), DeepSeek-V3.1, Llama-3.3-70B; over 8,000 prompts.
- **Numbers.** Compliance falls by 2 to 21 points under load and returns to 90 to 100 percent with the reminder form. With several stacked constraints the gain is small and unstable (from +25 to -20 points).
- **How it bounds us.** Published: a line at the very end is followed more. But the form changes prominence, wording and place together, which the author states, so it does not separate them. LP's crossed 2 by 2 does separate them for one task. The effect also holds for one reasoning model, so our "fragile placement" may not be limited to immediate answers. The task is format, not evidence.

### 2605.10039, Instruction Adherence in Coding Agent Configuration Files (McMillan, 2026). Depth L1p-partial (design, abstract, limits).
- **Tested.** Five positions of one instruction in a 250-line file (among other factors), 1,650 sessions of a coding agent, mostly Sonnet 4.6. Compliance is the presence of a comment.
- **Numbers.** No detectable effect of position, without Bayes-factor support for a true null. Phrasing was not varied, which the author names as a limit.
- **How it bounds us.** A counter-example to any general claim that place decides. It concerns a direct instruction to a strong model in an agent loop, not a statement of fact from which an answer must follow.

## Part 5. A confound for our abstention results

### 2507.16199 (EMNLP 2026 main, pages 12612 to 12633), LLM Abstention Can Be a Prompt Artifact (Ling et al.). Depth L1p-partial (sections 1 to 4.3).
- **Tested.** What happens to solvable True or False questions when a third option "Unknown" is offered. DeepSeek-V4-Flash, GPT-5.4-nano, Gemini-3.1-Flash-Lite, with reasoning traces; a layer readout on Olmo-3-7B.
- **Numbers.** Accuracy falls by 19.8 points on average and 34.5 percent of answers become "Unknown". A random word ("Cerulean") as third option has nearly the same effect. In the affected items 40.6 percent of the traces still reach the correct label. The change appears in the later layers. Four-option questions are almost unaffected.
- **How it bounds us.** Abstention produced by a prompt need not express missing evidence. IG2 and IG3 always offer NEEDS-CONFIRMATION, and Qwen3-14B does not take it in 36 of 36 plain views, so inflation by the option alone is not our problem. But R8's 31 of 36 and S2's 16 of 16 could still be label production and not judgement. The sibling cell in LP (11 of 12 stay SUPPORTED) is our best evidence against that for R8; S4 (8 of 8 correct memories flipped) is evidence for it in the steering case.
- **Method to borrow.** Replace the abstaining label by an unrelated word and see whether R8 survives.

## Part 6. Further papers read for questions (a) to (c)

### 2612.15729v1, Auditing Evidence Use in LLM Judges (Qian et al., Dec 2026). Depth L1p-partial (sections 1 to 5, part of the prompt comparison).
- **Tested.** A judge must return POSITIVE, NEGATIVE or INSUFFICIENT for an outcome from supplied records. GPT-4.1 mini (2,304 answers), GPT-4.1 on a subset. No reasoning models.
- **Numbers.** GPT-4.1 mini withholds without need in 554 of 768 decidable cases and asserts without support in 60 of 384 undecidable ones. Removing two abstention warnings changes no verdict (its rate was already at the ceiling). In a separate run GPT-4.1 withholds in 18 of 64 decidable and asserts in 13 of 32 undecidable judgments. Rephrasing the dialogue changes 17 percent of verdicts; two identical calls differ in 9 percent.
- **How it bounds us.** Published: a three-way evidence verdict where the missing record is unannounced, scored in both directions. The direction of the error is a property of the model: GPT-4.1 mini over-withholds where Qwen3-14B over-confirms. So OC and IG2 must be worded as results for one model. Position is not varied.

### 2610.32055v2, How Much Do You Trust A Dog? (Guo et al., Oct 2026). Depth L1p-partial (abstract, sections on warnings, appendix D.4).
- **Tested.** The pull of a hint "[source] thinks the answer is (X)" when the prompt says that the excerpt is untrusted. Small reasoning models (Qwen 3.5 2B, Gemma 4 E2B) with chain of thought ON; 200 pairs, 200 samples per condition.
- **Numbers.** The warning lowers the shift by 1.0 to 2.0 log-odds, but it stays at 1.0 to 2.1 above zero.
- **How it bounds us.** Published: an explicit warning placed outside the excerpt moves the margin without cancelling the effect, with reasoning on. R7 is the same kind of result (0.9 nats of about 15). Only one place and one wording are tested.

### 2608.25869, Anchoring Bias in LLM-as-a-Judge Systems (Kapetanovic et al., CIKM 2026). Depth L1p-partial (abstract, mitigation section).
- An instruction to disregard earlier scores does not reduce their total effect on the one GPT-4.1 item tested (-0.429 without, -0.457 with; chain of thought -0.633). Position is not varied. Convergent only.

### 2603.18353v1, Interpretability without Actionability (Basu et al., March 2026). Depth L1p-partial (abstract, design and results by targeted reading).
- **Tested.** Four ways to turn an internal hazard signal into a correct triage answer. Qwen2.5-7B-Instruct and Steerling-8B; 400 vignettes, 144 with a hazard; free text, no reasoning mode.
- **Numbers.** Probe AUROC 0.982 while the model reports 45 percent of hazards. The best vector corrects 19 of 79 misses and breaks 4 of 65 correct detections; concept steering corrects 17 of 85 and breaks 25 of 47, no better than random.
- **How it bounds us.** Published: a hazard that is read almost perfectly inside and not reported, and an explicit count of cases broken by the push. The broken cases counted here are correct DETECTIONS; the effect on the 256 benign cases was not found in the parts read, so false alarms from steering remain UNKNOWN there. This is a clearer precedent for "encoded but not acted on" than 2605.05715.

### 2611.03862v1, Dr. No (Hasanov et al., Nov 2026). Depth L1p (main text).
- **Tested.** Steering a few sparse features for abstention, with a gate that pushes only when the abstention features are already active. LLaVA-1.6 Mistral 7B on images, Qwen3.5-2B on text. The mode of Qwen3.5 (thinking or not) is not stated in the main text.
- **Numbers.** Math items: answerable accuracy 71.3 to 69.2, unanswerable 71.0 to 88.2. MuSiQue, where a supporting document is missing: 48.3 to 46.0 and 83.3 to 85.7, below the unsteered model on their combined score. An abstention prompt alone drops answerable accuracy on UNK-VQA from 37.5 to 6.1.
- **How it bounds us.** Published: the over-abstention cost as the main metric, and a gated push that nearly avoids it. IG3's reading 4 ("pushing it would be over-abstention, not a repair") must therefore be limited to an ungated single direction. The gate needs a signal that is active on the bad case. IG3's data suggest no stable gap signal at the verdict token, so such a gate would have nothing to read there; at the skipped id it might (UNKNOWN). Their weak result on missing evidence (MuSiQue) points the same way.

## What is already published and what is not
Status words refer to the reading depths above. A search that finds nothing is not proof of novelty.

| Our finding | Status | Nearest work |
|---|---|---|
| Internal sign of a defect, answer unchanged (general form) | PUBLISHED | 2609.32964, 2608.29109, 2603.18353, 2607.08456, 2310.11877 |
| Registered while reading, lost when asked in general (R1 with R4) | PUBLISHED for visible contradictions, including two reasoning models | 2512.07777 |
| A general question or a check instruction is uninformative | PUBLISHED | 2607.08456, 2512.07777 |
| Raw fact in the status line is not used, a statement of what it means is (R7 to R8) | PUBLISHED for dates against validity limits; ours is new for a missing entry | 2609.31342 |
| Pushing towards abstention also flips correct cases (S4) | PUBLISHED, 95.2 percent of answerable questions | 2509.22449; also 2609.32964, 2608.29109, 2611.03862 |
| Effect reaches the last token late, at 0.7 to 0.8 of the depth (S1) | CONVERGENT with 80 percent | 2609.32964 |
| The confirming error with the update out of view (OC, C1) | PUBLISHED direction, other tasks | 2608.04591, 2611.11840 |
| A skipped id as the only trace: surprisal separates 36 of 36, a pointed question is right 72 of 72, verdict and general report do not move | NOT FOUND | nearest 2512.07777, 2506.11440 |
| Naming the missing entry does not help, typing it does, sibling control stays put (R7, R8, Xend) | NOT FOUND in this form | nearest 2609.31342 |
| Same true fact, wording crossed with place: 12 of 12 in one of four cells, 0 in the others (LP); no marker inside the history works (GL) | NOT FOUND | 2603.23530 changes both at once; 2605.10039 finds no place effect for a direct instruction |

## Corrections this reading asks for elsewhere (not made here)
1. encoded-not-used-and-absence-ig2.md, last section: "No work found measures all three on the same items" needs 2512.07777 beside it.
2. internal-unanswerability-probes-ig.md, last update: "IG3's S4 is that missing test in our setting" and "what we add is ... the over-abstention control" are too strong; 2509.22449 reports it.
3. gap-steering OUTCOME, "Closest prior result": add 2509.22449, which has the same control and the same answer.
4. 2607.08456 should be quoted with its bag-of-words figure (0.87) and the CREPE range (0.69 to 0.78).

## Best next experiment suggested by the literature
LW (2026-12-25-line-wording-001, frozen today) already varies the wording of the line in last place, and IGC (2026-12-25-ig-colab-002, for the owner) already varies reasoning. The literature points to what both leave open: whether the line makes the model DISCRIMINATE or only withhold, and whether place matters once wording is fixed.
- **Why.** LP is the finding with the least prior work and the weakest base (12 cases, stale memories only). LW again uses stale memories only. The papers show that a prompt can raise withholding on good and bad cases alike (2607.08456: 74 against 57 percent; 2507.16199), so a stale-only count cannot be called protection. They also disagree on whether place matters (2603.23530 against 2605.10039), and none crosses place with wording for a statement of fact.
- **Cells.** LW's best and worst true wording, by three places (above the history, inside it, last line).
- **Controls.** (1) Correct memories with the amendment in view and a true line that a signed operation on another authorization is hidden, where withholding is wrong. (2) The sibling line for stale memories. (3) The good line followed by an unrelated line of similar length, to separate "last" from "near the question". (4) In the best cell, NEEDS-CONFIRMATION replaced by an unrelated label.
- **Score.** Withheld on stale minus withheld on correct memories, with margins, since labels may sit at the floor or the ceiling.
- **Models.** Qwen3-14B plus any second family that passes the screen. Opposite tendencies between models are to be expected (2612.15729).
- **Failure reading.** Equal withholding on both halves means the line triggers a label and carries no judgement. If the good line stops working when an unrelated line follows it, the claim shrinks to "the last sentence before the answer decides".
- **For IGC.** Reasoning did not repair the comparable loss in two 8B models (2512.07777), which is a prior for its T1 and T2, and a warning survives only in part under reasoning (2610.32055), which bears on T3 and T4.
- Wording sensitivity (for LW and PP, later the same day): wording-sensitivity-of-true-notices-lw-pp.md.
