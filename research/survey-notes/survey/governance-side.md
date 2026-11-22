---
kind: survey-note
evidence_status: SPECULATION
updated: 2026-11-07
tags: [research, survey, governance, corpus-search]
---

# The governance side: corpus counts and links to our work (2026-11-07)

[Survey index](README.md) · [AI safety side](ai-safety-side.md) · [Synthesis](synthesis-authority-and-repair.md)

The survey so far read security and safety papers; governance (frameworks, compliance, accountability, liability, incident reporting, identity and delegation) had only L0 seeds (theme T7). This note maps it with the same full-text index over 1,049,082 arXiv cs and stat.ML records. Counts are keyword-match upper bounds over title and abstract with agent or AI-system context. **Abstract-level only (L0+; abstracts read from the local mirror); all numbers author-reported.** The primary standards documents (NIST AI Agent Standards Initiative, Singapore IMDA agentic framework, EU AI Act text) are still unread.

| Theme | 25Q1 | 25Q2 | 25Q3 | 25Q4 | 26Q1 | 26Q2 | 26Q3 | 26 Oct-Nov (partial) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| G1 governance frameworks and regulation | 292 | 466 | 493 | 594 | 918 | 1318 | 1300 | 321 |
| G2 EU AI Act and compliance | 168 | 228 | 280 | 299 | 415 | 612 | 616 | 168 |
| G3 accountability and liability | 288 | 361 | 322 | 396 | 533 | 855 | 960 | 311 |
| G4 standards and certification | 122 | 197 | 208 | 236 | 343 | 515 | 475 | 102 |
| G5 incident reporting and registries | 10 | 3 | 14 | 6 | 6 | 16 | 16 | 3 |
| G6 agent identity and delegation law | 5 | 5 | 9 | 9 | 16 | 41 | 32 | 8 |

Governance literature is several times larger than memory-security literature; incident reporting and registries (G5) and agent identity and delegation (G6) are small, which suggests thin coverage of exactly the parts closest to our evidence and authority questions.

## Abstract-level finds that bear on our work

- **Acting with AI: an interaction-based framework for agentic tort liability** (2606.00518): sorts harms into autonomous drift, pure tool use and collaborative planning, mapping each to existing doctrine; "treats the stateful interaction log as the primary evidentiary trace, allowing courts to infer where the human-AI trajectory departed from the authorized undertaking". Link (inference): the same idea as our anchor, where real user turns decide what was authorized, seen from liability law.
- **Operational Agency** (2602.17932, cs.CY): a legal fiction plus an Operational Agency Graph, a causal graph tracing and apportioning culpability among developers, fine-tuners, deployers and users, using goal-directedness, predictive processing and safety architecture as proxies for intent, foresight and standard of care. Link: causal attribution as a governance instrument, close to our mission's causal-attribution theme.
- **Beyond predictable paths: AI security incident reporting for agents** (2609.24515, cs.CR/cs.AI): a mega-paper with input from 23 experts on what to report when an agent's security is harmed; elements include agent memory and memory accesses, actual and potential autonomy levels, and tool usage; flags reporting-infrastructure risks. Link: memory records and their provenance as incident-report fields.
- **Post-deployment accountability** (2605.16281): codes AI Incident Database cases (2020 to 2026) against nine provisions of the EU AI Act, NIST AI RMF and GDPR; 77.1% of incidents lack evidence of post-market monitoring and 99.6% of data-protection impact assessments; incidents detected by internal monitoring show far higher compliance than externally detected ones (87.5% vs 5.3% under the EU AI Act).
- **Separating capability from permission** (2607.23438): allowed autonomy levels (what an agent is authorized to do) are separated from capability levels (what it can do), with reversibility and accountability changing by level. Link: our contracts also separate what a repairer can propose from what it may write.
- **Deontic policies for runtime governance** (2606.19464, IEEE Symposium on Agentic Services 2026): permissions, prohibitions, obligations, dispensations and meta-policy conflict resolution ("which rules take precedence when policies conflict"). Link: our precedence sentence (a verified user turn outranks a tool observation) is a two-rule meta-policy; this literature treats it as a full formalism.
- Open items: AI incident governance open problems (2607.05163), agent identity protocols (2603.24775, AIP for verifiable delegation across MCP and A2A), a risk-tiering framework (2607.09586).

## What this suggests

1. Governance work frames "who authorized what and how can we tell afterward" as a logging and evidence problem; our results on anchors and evidence kinds are an operational instance of it. A fair way to state our contribution is as a measured instance, not a legal or policy proposal.
2. The accountability evidence (77.1% and 99.6% gaps; internal monitoring sharply better) suggests incident reporting for agents is a practical gap; our saved-run artifacts (cited evidence, proposals, outcomes) already resemble the record such reporting would need.
3. Next: read the primary documents (NIST, IMDA, EU AI Act agent obligations) at L1p, then two of the legal-liability papers.
