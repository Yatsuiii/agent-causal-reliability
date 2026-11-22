# Literature and open-source survey (protocol, 2026-11-06)

Goal: broad, systematic coverage that feeds a publishable year-long program on causal
reliability and recovery in long-horizon agents, framed for AI safety and AI system
governance. "Every paper" is not reachable (tens of thousands of agent papers a year);
the commitment is a written search, a coverage log, and honest depth labels.

Existing map to build on, not redo: docs/literature.md (~20 works), reading dossiers
001-018 (attribution, replay, recovery contracts, tau-bench, memory repair, DART, UndoBench).
Known gap: safety/governance literature (memory poisoning, instruction authority and
provenance, agent audit and accountability, AI control, rollback/undo, incident reporting,
standards such as NIST/EU AI Act agent guidance, red-team benchmarks for agents).

Sources: arXiv (cs.AI, cs.CR, cs.SE, cs.LG), Semantic Scholar, OpenReview, ACL anthology,
GitHub (repos linked from papers, plus topic search), Hugging Face datasets, official docs.
Method: seed queries per theme, forward/backward citation snowballing from each included
work, repeat until a round adds no new included works for that theme (saturation), dedupe
by arXiv id/DOI/repo URL.
Themes: T1 memory poisoning and agent memory security; T2 instruction authority,
provenance, prompt injection through tools; T3 rollback, undo, transactional agents;
T4 failure attribution and counterfactual replay (extend existing); T5 agent oversight,
control protocols, monitoring; T6 audit trails, logging, accountability, incident databases;
T7 governance and standards for agentic systems; T8 evaluation validity and benchmark
contamination for agents.
Depth labels per entry: L0 title/abstract only; L1 full paper read; L2 method details and
code inspected; L3 reproduced locally. Never cite an L0 work for a claim beyond its abstract.
Entry fields: id, theme, title, venue/date, url, repo/data url, depth, what it measures,
what it does not, relevance to our design (use, baseline, contrast, ignore), risks.
Inclusion: addresses an agent memory/state/recovery/authority/oversight mechanism with a
checkable method or data; exclude marketing posts and unreviewed claims without artifacts
(list them as excluded with reason, do not drop silently).
Outputs: COVERAGE.jsonl (every candidate seen, with decision), per-theme notes, and a
gap/novelty table that separates engineering novelty, product differentiation and
scientific novelty. Claims labeled VERIFIED / PARTIALLY VERIFIED / ASSUMPTION / UNKNOWN.
Limits to report: search tool recall, paywalls, date cutoffs, what was only skimmed.

## arXiv metadata source log (2026-11-06)

OAI-PMH harvest (oaipmh.arxiv.org/oai; the old export.arxiv.org/oai2 now 301-redirects there): worked for
about 78 daily windows (2026-08-21 to 2026-11-06, 75,599 papers), then ListRecords/ListIdentifiers for other
days began hanging with zero bytes after 60-100 s, while Identify (0.5 s) and an already-fetched, cached day
(1.8 s, 2 MB) still answered. Diagnosis: the origin backend times out on uncached queries; not a block on us
and not another endpoint move. The harvester was stopped (it kept retrying into the hang).
Replacement for the bulk: Hugging Face dataset librarian-bots/arxiv-metadata-snapshot (last modified
2026-10-27, 3,224,635 rows, 11 parquet shards, 2.7 GB), ingested filtered to cs.* and stat.ML into
claude_scratch/lit_survey/papers_all.sqlite by hf_ingest.py. Together with the 2026-08-21..11-06 OAI windows
this covers arXiv with no gap, at the snapshot's own freshness (a mirror, not arXiv itself: verify a sample
against arxiv.org before relying on any record). The GCS bucket arxiv-dataset holds only a 2020-08 snapshot.
