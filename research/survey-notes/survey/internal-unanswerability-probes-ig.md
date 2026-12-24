# Prior art for IG: hidden-state probes for unanswerability and missing evidence (2026-12-19 daily tick, $0)
Purpose: the IG lane (research/2026-12-16-internal-gap-probe-001) had no lane-specific reading (wide-scope-lanes-prior-art.md listed only Plato's Key). This note bounds what IG can claim and led to today's offline IGL analysis (research/2026-12-19-ig-lexical-baseline-001). All numbers are author-reported.

## The closest work

### Knowing When Not to Answer: cross-domain and multi-turn generalization of latent underspecification signals (Kaminski et al., ITMO; arXiv 2610.08413, 6 Oct 2026; depth L1p-partial: method, results summary and limits read from the PDF text)
- Same read-out as IG: one prompt-only forward pass, residual at the last prompt token, l2 logistic probe per layer, label-shuffle nulls. Six open models (Qwen3.5-9B, Qwen3.6-27B, Gemma-4 12B and 31B, Ministral-3-8B, Granite-4.1-8B) plus R1-Distill-Qwen-7B as an anchor.
- Probes transfer within a 'ground' of unanswerability: missing quantity in math (AUROC 0.77 to 0.97) and missing answer in a passage (SQuAD 2.0 to MuSiQue, 0.77 to 0.90). 'Known-unknown' probes do not carry to math, and that split is fragile under lexical controls.
- Every probe is reported beside a TF-IDF baseline on identical splits and a lexical residualization (remove the TF-IDF-predictable part of the hidden state). Turn-level answerability in dialogue is recoverable in-structure but no better than TF-IDF; single-turn probes fail zero-shot on dialogue (0.20 to 0.55 at mid and late layers).
- A probe gate fires far above chance on underspecified turns but does not beat vanilla generation or a one-line prompt end to end. No steering: 'all probe results are decoding claims, not causal ones'.
- For IG: the method is the same, and the missing-evidence-in-context ground is the closest to IG's G view. Not covered there: a gap that is visible only as a relation (a skipped id) with identical content, and a causal test. Lesson taken: report a surface baseline (done today as IGL).

### The Curious Case of Hallucinatory (Un)answerability (Slobodkin, Goldman, Caciularu, Dagan, Ravfogel; EMNLP 2023, arXiv 2310.11877; depth L1p-partial, first 100k characters of the HTML)
- Flan-T5-xxl, Flan-UL2, OPT-IML; SQuAD 2.0, NQ, MuSiQue; linear probe on the last layer at the first generated token; F1 about 76 to 90 for answerable vs unanswerable while the models still answer. Control: the non-contextual embedding layer (F1 15 to 48); no bag-of-words baseline. Intervention: LEACE erasure of the direction lowers abstention-relevant F1 (Flan-UL2 50.1 to 31.2), which is a causal read in the removal direction only.
- For IG: the 'encoded but unsaid' reading (IG P3) has this precedent for missing answers in extractive QA. IG's difference: the missing item is a superseding record, so the answer the model gives is plausible on the visible evidence, not a hallucination.

### Answering the Unanswerable Is to Err Knowingly (Liu, Liu, Sun, Hu; AAAI 2026, arXiv 2508.18760; depth L1p-summary)
- Reasoning models (R1-Distill 7B to 14B, Qwen3 8B and 14B) on math with missing conditions: per-layer probes on attention output reach AUROC 0.88 to 0.94, and probe accuracy rises along the reasoning trace. A probe-triggered instruction plus early exit raises abstention (for example R1-Distill-Qwen-7B 21 to 74 percent on SUM) with answer accuracy about flat.
- For IG: the intervention is a prompt triggered by a probe, not a vector, so IG's P4 (adding the direction) is a different and stronger causal test. Their 'knows but answers' framing is the closest to C9's mirage at the representation level; their missing information is in the question, not in a ledger.

### LLMs Know More Than They Show (Orgad et al.; ICLR 2025, arXiv 2410.02707; depth L0+, abstract and summaries)
- Error signals concentrate in the exact answer tokens; detectors do not transfer across datasets, so 'truthfulness' is not one direction. For IG: read the probe within the task only; no claim of a general 'missingness' direction.

## Others at L0 (snippets only)
- Entropy-neuron abstention steering on AmbigQA and SituatedQA (EMNLP 2025 main, 2025.emnlp-main.813): steering neurons moves outputs between abstaining and answering. A causal handle precedent for IG P4.
- Dr. No (arXiv 2611.03862): feature steering for epistemic abstention in vision-language models, separated from safety refusal.
- Layer-wise probing for Refer / Infer / Abstain under insufficient context (UncertaiNLP 2026, 2026.uncertainlp-main.39): Infer vs Abstain is the hardest split; some models reach it by abstaining indiscriminately.
- LatentRefusal (ACL Findings 2026, 2026.findings-acl.1007): an intermediate-layer answerability probe gating Text-to-SQL, F1 about 88 percent on Llama-3.1-8B and Qwen3-8B.
- AbstentionBench (2506.09038): reasoning fine-tuning lowers abstention about 24 percent on average.

## What this means for IG and C9
- Precedent (VERIFIED at the depths above): answerability under missing context is linearly decodable at the last prompt token in 7B to 30B open models, often while the model answers anyway. So an IG P2 or P3 success would replicate a known direction in a new construction; it is not a new kind of finding.
- What stays new if IG works (ASSUMPTION until the run): (1) the gap is relational, not lexical: IGL shows bag-of-n-grams baselines are at chance on G vs C (word 0.56, digit-split 0.49, character 0.58, LOCO), so a hidden-state probe at 0.75 would be reading a sequence break, not a word; (2) the stale answer is consistent with every visible line, the C9 mirage, rather than an unsupported guess; (3) P4 adds a direction rather than erasing one or prompting.
- Caution from 2610.08413: probe gates did not beat a one-line prompt end to end. If IG P2 holds but P4 fails, the practical answer is still the code-side gap check (IGL's gap detector flags G 36/36, C 0/36), which C9's controller already is.
- IGL also shows the IG V vs C probe is largely lexical (word TF-IDF 0.85), so it is not a check on the id-pattern confound; P4 is.
Update 2026-12-25: IG reading on encoded-but-not-used abstention and absence detection, see encoded-not-used-and-absence-ig2.md.
## Update 2026-12-25 (night): three of the L0 entries read (L1p-partial, targeted local read of the PDF text; numbers author-reported)
- 2025.emnlp-main.813, Sparse Neurons Carry Strong Signals of Question Ambiguity (Zhang et al.; correction: the paper calls them ambiguity-encoding neurons, not entropy neurons). Mistral 7B, Llama 3.1 8B, Gemma 7B. A mean difference between abstaining and answering examples, restricted to a few neurons and added to the hidden state, moves direct answers to abstention (Llama 52.0 percent on SituatedQA; vanilla is 0 by selection) and the reverse direction moves abstentions to answers. Side effects are tested by a classifier's false positives on TriviaQA (89 to 98 percent accurate) and by whether existing abstentions survive (above 92 percent). The steering itself is not applied to clear questions. IG3's S4 is that missing test in our setting: the same push flips correct memories 8 of 8. So a steering result without this control does not show that the direction carries the reason to abstain.
- 2026.uncertainlp-main.39, Refer, Infer, or Abstain (Kalbaliyev and Sirts). Llama, Qwen2.5 (1.5B to 7B) and Gemma on QuAIL; infer against abstain is the least separable pair in the layers, and Qwen2.5 over-abstains (only 26 to 31 percent of its abstentions fall on questions that need one). No causal test, stated as a limit. Contrast: our ledger items make Qwen commit, not over-abstain, because every visible line supports the memory.
- 2026.findings-acl.1007, LatentRefusal (Ren et al.). A trained probe on a middle layer (half depth best on Qwen3-8B) gates text-to-SQL before any token is produced. Deployment form of the same idea; needs labelled unanswerable queries, while a ledger can compute the missing entry in code.
Reading for IG3 (ASSUMPTION beyond the three papers): steering to abstention is known; what we add is the contrast between a trace that is encoded and a line that is acted on, and the over-abstention control.
