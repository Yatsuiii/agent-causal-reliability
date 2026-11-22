---
kind: survey-index
updated: 2026-11-06
tags: [research, survey, navigation]
---

# Literature and open-source survey

[Research home](../INDEX.md) · [Protocol](survey-protocol.md)

Purpose: find baselines, benchmarks, methods and data to build a useful, well-supported claim for the one-year program (AI safety and AI system governance framing). Novelty policing is not the aim. The survey is broad at the metadata level (GitHub repos, arXiv cs papers screened mechanically outside the vault) and narrow at the reading level. Each entry carries a depth label: L0 title/abstract or search snippet only, L1 full paper read, L2 method and code inspected, L3 reproduced locally. An L0 entry supports no claim beyond its abstract.

## Themes

| Theme | Note | Status |
|---|---|---|
| T1 memory poisoning and agent memory security | [T1](t1-memory-poisoning.md) | L0 seed |
| T2 instruction authority, provenance, injection through tools | [T2](t2-authority-provenance.md) | L0 seed |
| T3 rollback, undo, transactional agents | [T3](t3-rollback-undo.md) | L0 seed |
| T4 failure attribution and counterfactual replay | existing: [literature map](../literature.md) | extend |
| T5 oversight, control protocols, monitoring | [T5](t5-oversight-control.md) | L0 seed |
| T6 audit trails, logging, accountability, incidents | not started | |
| T7 governance and standards for agentic systems | [T7](t7-governance-standards.md) | L0 seed |
| T8 evaluation validity and benchmark contamination | not started | |

## Data location and limits

Crawl databases (GitHub repo metadata, arXiv cs metadata, coverage log) live outside the vault on the Windows scratch area and are never indexed. Only curated notes enter the graph. Search-tool recall, paywalls and what was only skimmed are reported per note. Generated graph notes are navigation, not evidence.

## Paper-to-code screen (2026-11-06)

GitHub keyword and topic search finds few research repos: of 78,756 distinct repos linked from arXiv abstracts or comments (1.03M cs and stat.ML papers scanned, 81,357 links), only 850 were in the crawled repo database (about 1%). So the survey starts from papers that link code, screened by theme keywords on title and abstract, and treats the repo crawl as a secondary source. The screen is mechanical and noisy (for example "checkpoint" matches model checkpoints); every hit is L0 until read. Papers with code links and agent or LLM context per theme (keyword matches): T8 evaluation 10,199; T4 attribution 1,420; T6 audit 957; T3 rollback 675; T5 oversight 582; T2 authority 427; T1 memory poisoning 193. Newly surfaced candidates are listed in the theme notes. Method scripts and databases stay outside the vault in the survey scratch area.
