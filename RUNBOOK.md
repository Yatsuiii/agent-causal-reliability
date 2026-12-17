# Runbook for the cloud session

## Setup
1. Python 3.11+, `pip install graphifyy numpy scikit-learn scipy networkx` (graphify needs no API key).
2. Env secret: META_API_KEY (set by the owner in the cloud environment; never commit it). Run Meta experiments as `PROVIDER=meta META_CAP_USD=60 TAG=... python3 run.py <mems.json> <arm> meta` from research/2026-11-07-eal-repair-001 (arms A,B,C,R,F,T,U; see PROTOCOL.md). The spend ledger meta_spend.jsonl must be committed back so the cap survives across sessions.
3. Daily tick: read the latest OUTCOME.md and PROTOCOL.md of the active experiment, preregister, freeze, run, score, write OUTCOME.md, update WORKING_CLAIMS.md and the survey-notes. Keep depth labels honest.

## Checks (no API calls)
- `python3 tools/verify_freezes.py`: every FREEZE*.sha256 against its files; known older mismatches are listed in tools/freeze_known_drift.txt.
- `python3 tools/rerun_offline.py [filter]`: reruns the offline scorers, analyses and scenario builders in a temp copy and checks they reproduce the committed files.
- `pip install pytest` then `python3 -m pytest`: the two checks above, the claim numbers recomputed from scores, the metacall harness with the API mocked, and the older contract and gate unit tests. About a minute.

## Graph of the notes
`python3 survey-scripts/build_notes_graph.py research` then, from research/survey-notes/graph, run graphify build_from_json, cluster, and the exports to_json, to_html, to_obsidian (see survey-scripts/vault_refresh.sh for the exact call). The result (graph.json, graph.html, obsidian-graph/) is what the previous sessions called the vault.

## Large corpus (optional, not in this bundle)
The paper/repo databases (6.2 GB: arXiv metadata of 1.05M papers with FTS5 index, GitHub crawl of 1.64M repos, 64k READMEs, 81k paper-to-repo links) were not copied. To rebuild: download the arXiv metadata snapshot (the Kaggle arXiv dataset or OAI harvest, see survey-scripts/arxiv_harvest.py), build the FTS index with survey-scripts/build_fts.py, crawl GitHub with survey-scripts/crawl.py (needs a GitHub token via gh auth; unfiltered; 30 search keywords; about 3 days of API time), then run corpus_stage1.py and corpus_stage2.py (paths inside are hard-coded to the old Windows mount; change SRC and V). Not needed for the experiments.

## Known gaps in this bundle
- Original reading notes were deleted and rebuilt from transcript records (research/survey-notes/README.md); edits made by script after first write may be missing.
- Theme notes t1..t7 and s are regenerated from COVERAGE.jsonl.
- Raw model outputs are in each experiment's runs/ (about 70 MB for EAL).
