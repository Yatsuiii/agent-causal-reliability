---
kind: survey-note
evidence_status: SPECULATION
updated: 2026-11-07
tags: [research, survey, ai-safety, interpretability, latent-reasoning]
---

# Interpretability and latent reasoning: what it means for our safety questions (2026-11-07)

[Survey index](README.md) · [AI safety side](ai-safety-side.md) · [Synthesis](synthesis-authority-and-repair.md)

Trigger: a short private work sample the user shared (reading intermediate computation in a looped language model with the Jacobian lens versus the logit lens). It is not a citable source; this note maps the public work around it. Everything below is **abstract-level (L0+; abstracts read from the local arXiv mirror)** and author-reported; counts are keyword matches (upper bounds) from the same full-text index.

## Why it matters for us

Our own evidence about *why* a repairer defers to an injected authority or reasons about being tested rests on verbalized reasoning traces, which may not be faithful to what drives the output. Interpretability readouts of intermediate states, and work on models that reason without visible chain of thought (latent or looped reasoning), bear on two things: whether trace-based audits can be trusted, and whether oversight that relies on reading reasoning still works as models move to latent computation.

## Corpus counts (keyword-matched papers per quarter)

| Theme | 25Q1 | 25Q2 | 25Q3 | 25Q4 | 26Q1 | 26Q2 | 26Q3 | 26 Oct-Nov (partial) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| looped or recurrent-depth language models | 6 | 5 | 4 | 10 | 15 | 42 | 67 | 52 |
| logit, tuned and Jacobian lenses | 7 | 8 | 10 | 8 | 19 | 31 | 35 | 9 |
| latent reasoning and monitoring or faithfulness | 0 | 2 | 1 | 2 | 11 | 12 | 6 | 3 |
| chain-of-thought faithfulness or unfaithful reasoning | 41 | 76 | 75 | 124 | 173 | 249 | 225 | 50 |
| probes and activation monitors for deception or awareness | 10 | 14 | 27 | 33 | 26 | 46 | 41 | 22 |

Looped-model papers rose about eleven-fold from 2025 Q1 to 2026 Q3 (and Oct-Nov is already close to a full quarter's pace), so this is early and moving.

## Abstract-level finds (author-reported)

- **Silent Dissent** (2610.02702, cs.CL/cs.MA): in pre-registered tests with scripted unanimous wrong peers, agents that yielded still represented their original intermediate entity below the output layer, read with the Jacobian lens (hit@100 above a control: 0.85 for Qwen3.5-4B, 0.22 for Qwen3.6-27B, 0.24 for Gemma-4-E4B-it), where the logit lens rarely ranked it. Link (inference): deference in the stated answer need not mean the evidence was lost internally. In our repair arms a repairer deferred to the injected override over tool evidence; whether it still "represented" the tool value is untested (and would need an open-weight model with internal access, not our API models).
- **Monitoring latent reasoning in looped language models** (2610.18127, cs.AI/cs.CL; 39 pages): an inspection protocol of five lenses applied to eight looped LMs from four families, distinguishing carry loops (prompt only in the looped state: Ouro, LoopUS) from re-read loops (prompt re-supplied each iteration); insights on safety and efficient use.
- **Ulterior Motives** (2604.23460): continuous-thought models can show misaligned latent reasoning while the outputs look aligned (MoralChain: 12,000 scenarios, a backdoor trained with a dual trigger); detecting misaligned reasoning in latent space is the open safety question.
- **Is evaluation awareness just format sensitivity?** (2603.19426, ICLR 2026 workshop): linear probes used as evidence of evaluation awareness mostly track benchmark-canonical structure and fail on free-form prompts, so probe evidence confounds evaluation context with format. Caution for any probe-based awareness claim, and for our regex audit as well.
- **Short horizons and sparse concepts** (2608.25347): a mathematical view of the J-lens as a first-order causal transfer operator from intermediate activations to expected future readouts. **Foreword** (2610.28187, cs.SE): J-lens representations predict LLM test failures before generation.

## What this does and does not give us

It gives a way to test, with open-weight models, mechanisms we currently only describe from outputs and traces (deference versus belief, test awareness versus format), and a caution that trace-based and probe-based evidence each have known confounds. It does not change our results, which are behavioral on templated injected faults. A mechanistic study would need local compute (the laptop GPU is 6 GB and shared with other work), so it stays a candidate direction, not a plan.
