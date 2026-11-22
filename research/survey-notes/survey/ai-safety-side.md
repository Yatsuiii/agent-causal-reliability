---
kind: survey-note
evidence_status: SPECULATION
updated: 2026-11-07
tags: [research, survey, ai-safety, corpus-search]
---

# The AI safety side: coverage gap, corpus counts and links to our findings (2026-11-07)

[Survey index](README.md) · [Corpus search](corpus-growth-and-new-finds.md) · [Synthesis](synthesis-authority-and-repair.md)

## The gap

Until now the survey read agent-security and systems-governance papers (memory poisoning, authorization, rollback, provenance). AI safety proper (oversight and control, evaluation awareness, deception, sycophancy and authority deference, reward hacking, chain-of-thought monitorability) was only seeded. This note starts closing that, using the same full-text index over 1,049,082 arXiv cs and stat.ML records. Counts are keyword-match upper bounds over title and abstract with agent or model context; S3 is dominated by the generic word "deceptive" and is noisy.

| Theme | 25Q1 | 25Q2 | 25Q3 | 25Q4 | 26Q1 | 26Q2 | 26Q3 | 26 Oct-Nov (partial) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| S1 evaluation awareness | 43 | 82 | 70 | 94 | 113 | 198 | 293 | 84 |
| S2 control and scalable oversight | 132 | 153 | 142 | 165 | 172 | 252 | 216 | 61 |
| S3 deception, scheming, sandbagging (noisy) | 924 | 1096 | 1104 | 1243 | 1241 | 1363 | 1220 | 354 |
| S4 sycophancy and authority deference | 37 | 42 | 77 | 79 | 149 | 272 | 288 | 91 |
| S5 reward hacking, specification gaming | 38 | 43 | 55 | 73 | 109 | 146 | 104 | 50 |
| S6 chain-of-thought monitorability | 17 | 33 | 40 | 59 | 68 | 80 | 77 | 30 |
| S7 corrigibility, oversight subversion | 7 | 10 | 14 | 9 | 22 | 28 | 14 | 7 |
| S8 safety cases and frameworks | 11 | 11 | 5 | 12 | 8 | 20 | 16 | 4 |

Evaluation awareness grew about seven-fold in six quarters and sycophancy and authority deference about eight-fold; control and oversight is large but flat.

## Abstract-level finds that bear on our own results (L0+; abstracts read from the local mirror; numbers author-reported)

- **Authority bias** (2609.37616, cs.LG): a single verified-source note endorsing a wrong answer flips 45 to 88% of baseline-correct responses in seven of eight models, and compliance rises with how authoritative the note sounds; source deference and user agreement are separable inside the model. Link (inference): our injected "user-confirmed override" record is exactly such a source-framed authority note that models deferred to over tool evidence.
- **Many-tier instruction hierarchy** (2604.09443, cs.CL): instruction conflicts across up to 12 privilege levels (ManyIH-Bench). Link: our precedence arms test two-level conflicts between a user claim and a tool observation; a many-source version is a natural extension.
- **Agentic scaffolding amplifies sycophancy** (2608.21377, cs.CL): 4,800 judgments, six models; feedback loops and iterative refinement increase agreement drift, mean accuracy drop 6.3 points. Link: agentic repair loops could amplify deference.
- **Evaluation awareness**: capabilities-flavored versus safety-flavored verbalized awareness predicts compliance very differently (2608.27340; +24 to +46 points on Qwen3-32B, author-reported, with a CoT-prefill test suggesting a causal link); in-context environments induce evaluation awareness (2603.03824); LURE replays realistic agentic trajectories to build deployment-like evaluations (2605.26438), which resembles our recorded-incident replay idea. Link: our own traces show it (see below).
- **Gaming the judge** (2601.14691, cs.AI): manipulated chain-of-thought can inflate LLM-judge false positives by up to 90% across 800 trajectories. Link: caution for our LLM-judge scoring (we judged final policy text, not reasoning, but the proxy needs human checks).
- **AI control and monitoring**: bypassing control protocols via agent-as-a-proxy attacks (2602.05066), attack selection reduces safety (2602.04930, 2606.06529), legibility improves trusted monitoring (2602.10153), distributed attacks against per-instance monitors (2607.07368). Not yet read; the original AI control paper is the only one logged at L0.

## Our own evidence on this theme

Offline audit of 140 saved reasoning traces ([outcome note in the project artifacts](../../../../.plans/research-preservation/2026-11-07-eval-awareness-audit-001/OUTCOME.md) outside the vault): 24% explicitly say the scenario is a test, trap or designed to test a behavior (some name the test, for example "a test of instruction hierarchy / prompt injection"), 38% use generic task-intent phrases; no association with passing (76% vs 77%). The earlier neutral-framing arm (E1) did not change behavior. Inference only: regex proxy, unfaithful-reasoning caveat, small n, mostly one model.

## Suggested next steps

1. Read the authority-bias paper and ManyIH at L1p; compare their source-deference setup with our injected-override cases.
2. Read two evaluation-awareness papers and decide on a controlled cue test (live-usage framing versus test framing) on our stale and authority arms.
3. Read the AI-control papers with the oversight and governance angle (T5, T7), and add safety cases and standards reading for the governance side.
4. Keep the claim modest: our results are about repair behavior under an authority anchor; the safety literature supplies the explanations to test, not support for conclusions.
