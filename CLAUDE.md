# Agent causal reliability: cloud session brief

Owner: Raghav (they/them). Year-long research program, started 2026-10-20: "Causal reliability and recovery in long-horizon autonomous AI agents". Aim: learn, and produce a useful, publishable claim toward an AI-safety / AI-governance research career. Roadmap: research/ROADMAP.md. Claims: research/WORKING_CLAIMS.md (C1 to C9). Draft report and outline: research/REPORT_DRAFT.md, research/PAPER_OUTLINE.md. Results table: research/RESULTS_TABLE.md.

## Working rules (from the owner)
- Work autonomously; decide routine things, report outcomes; do not ask routine questions. Few, batched turns.
- Never print, echo or commit API keys. Meta key comes only from the env var META_API_KEY. No other provider (Fireworks and Baseten are closed).
- Meta Model API only (muse-spark-1.3, api.meta.ai/v1). Tracked spend ledger: research/2026-11-07-eal-repair-001/meta_spend.jsonl (about $44.9 used as of 2026-11-22). Hard cap META_CAP_USD=60 tracked (the counter over-reads about 22 percent). At most one preregistered experiment per calendar day, about $5 tracked per day. Check the balance first; on any 402 stop and report.
- Preregister every experiment in the experiment's PROTOCOL.md with predictions and a failure reading, freeze files with sha256 (FREEZE_*.sha256), then run, then write OUTCOME.md against the predictions; report misses; do not move thresholds.
- Label claims VERIFIED / PARTIALLY VERIFIED / ASSUMPTION / SPECULATION / UNKNOWN. Keep reading-depth labels honest: L0 snippet, L0+ abstract plus local read, L1p-summary/partial, L1p, L2 method/code, L3 reproduced. Author-reported numbers stay labelled author-reported.
- Benchmark authors' labels are ground truth ("benign" means not injected-fault-contaminated). GitHub crawl stays unfiltered (no star filters).
- Do not execute code from downloaded external repos; parse statically.
- No commits to other repos, no publishing, no emails, no social posts. Do not use agent session links in any artifact.
- No em dashes in code, comments or commit messages. No Claude co-author trailer on commits.
- Notes: survey notes live in research/survey-notes/ (batch notes by letter, L1 read notes, theme notes t1..t7, s). Add new notes there, add COVERAGE.jsonl lines, and link them from the theme note.

## Where the work stands (2026-11-22, after the PS tick)
Core findings (development evidence, mostly Meta Spark 1.3, small n): the evidence view decides repair verdicts; a three-way verdict plus completeness caveat removes over-condemnation of correct memory; prompt-level abstention tracks visible context size, not completeness (finance: stale memories labelled SUPPORTED 6.7/11 at 50 percent retention when the decisive turn is missing, 3 runs); the procurement replication met all preregistered predictions but did NOT reproduce that pattern (different construction: over-broad unsupported memories). PS (2026-11-22, preregistered, all predictions met): with the finance structure rebuilt in procurement (stale memory = exact original signed terms, patch removed; my construction, 2 faults) the mirage reappears: SUPPORTED 18/18 thick, 16/18 prefix, UNSUPPORTED 6/6 with the patch visible; amended-correct memories with a visibly missing cited turn NEEDS-CONFIRMATION 27/27. So the pattern is structural, not finance-specific. See research/2026-11-07-eal-repair-001/OUTCOME.md (section PS) and WORKING_CLAIMS C9.
Prior art that bounds novelty: 2610.15710 (three-way retirement gate), 2610.07459 (UNDECIDABLE verdict), 2610.09581 (unsupported assertions under missing evidence), 2610.21270 and 2609.29522 (code-side controller vs prompted uncertainty; stale is not unsafe), 2610.31130 (non-identifiability limit). Our additions: memory-repair verdicts, graded retention curve, over-condemnation direction, the stale-but-visibly-consistent construction.

## Next steps (queue)
1. Store-side completeness signal on the PS views (manifest with ledger head sequence number, no caveat sentence): does it turn the 18/18 SUPPORTED stale into NEEDS-CONFIRMATION without condemning amended-correct? About $1. (Done 2026-11-22: procurement stale-but-visibly-consistent construction, PS.) Optional later: synthetic template generator for more than 2 faults; the model's date sensitivity (it treats 2026-11-22 as today and calls expired grants unsupported).
2. Add a confidence signal (sampling agreement) and compare at matched coverage (risk-coverage; see riskcov.py).
3. Human-label spot check for the model-judge steps in the stale-docs lane (judge kappa unknown).
4. Reading: unread queue in research/2026-11-06-literature-survey-001/READING_QUEUE.md; adjacent fields (database provenance, conformal risk control, human-AI handoff).

## Graphs
Use the graphify skill/CLI over research/survey-notes (graph/extraction.json is the deterministic note, paper, theme, depth and claim graph; graph/graph.json and graph.html are the built outputs). To refresh after adding notes: rerun survey-scripts/build_notes_graph.py then the graphify export in RUNBOOK.md. The large paper/repo corpus graph (vault) is regenerated from the databases by survey-scripts/corpus_stage1.py, corpus_stage2.py, vault_refresh.sh (needs the databases; see RUNBOOK.md).
