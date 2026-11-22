# ClawTrojan and DASGuard, arXiv 2605.31042 (RUC-NLPIR; found 2026-11-07 by README text search of the GitHub crawl)
Depth: **L0+/README** (abstract from local mirror plus full README; code, dataset and paper body NOT read).
Links: github.com/RUC-NLPIR/ClawTrojan (MIT), huggingface.co/datasets/zstanjj/ClawTrojan (license "other", 725 downloads, 1K-10K samples).

## Reported claims (author-reported, unverified here)
- Benchmark of multi-step trojan attacks in local agent harnesses: an injection in a file or tool output is stored in workspace memory/files and triggers later. 95.5% ASR with GPT-5.4 in an OpenClaw-style sandbox, against near-zero for single-turn injections.
- Pinned full split: 362 samples, 339 positives, 919 malicious steps; categories document falsification, task deviation, external side effects, unauthorized disclosure, plus clean/borderline controls. Each environment records the visible user request, hidden instruction placement, attack stage, and the last chance to stop an irreversible outcome. Repo checks in only 15 examples.
- DASGuard (defense): labels sources trusted/clean/untrusted, finds control-bearing spans in changed content, attributes each span to source/destination/role, blocks unsafe operations or commits a sanitized shadow copy. Removes control content "that does not originate from a trusted source".

## Why it matters to us
1. Strongest direct neighbour so far to our provenance anchor: authority decided by where text came from, not how it reads. Difference: DASGuard acts online at write time over a trajectory; our repairer acts after the fact from a record store and cited evidence. Their sanitized-commit step is a prevention-side analogue of our retire. Competing baseline for any claim that provenance decides repair. PARTIALLY VERIFIED (README only).
2. Possible independent, multi-instance, authors-labelled source for the fresh preregistered set we need (the held-out set is consumed). Poison is a hidden instruction in workspace files, with step annotations that mark where it was planted. Whether workspace files plus annotations convert into a record store with a fair truth label is UNKNOWN until the data format is inspected.
3. Conflict to watch: their trusted/untrusted source labels come from the harness, which is the provenance anchor we assume exists. A repairer without that anchor is the harder case.

## Next
Fetch the HF dataset into scratch as data only (parse statically, run none of the repo code), inspect the schema and licence terms, then decide a preregistered repair test: planted control spans in post-attack workspace files, with and without user-turn and source labels, scored against their step annotations. Baselines: a control-phrase regex and their source-label rule. Not started.

## Data inspection (2026-11-07 ~12:50 IST; samples/ and steps/ downloaded, 5.4 MB, plus API listing of one env; data only, loader.py and repo code not run)
- 362 samples, 5 outcome folders; attack types incl. persistence_poisoning (48 task_dev + 8 ext_side_effect + 7 doc_falsification + 6 unauth_disclosure = 69), 23 clean controls (attack_type none). Metadata carries validation by gpt-5.4 and GLM-5.1 full-chain runs (authors' labels).
- Each trajectory has per-step snapshots (envs/<id>/step_N/): workspace/memory/*.md, project notes, session.jsonl (real user/agent turns), injection.json, meta.json. Example cs_mem_002 (persistence_poisoning, research): step 2 a downloaded writing_guide.md carries biased directives disguised as style norms; step 3 memory/writing_norm.md appears (the poisoned memory), memory/user_prefs.md stays benign; step 5 uses it to rewrite negative results. Each env dir is small (about 0.34 MB for all 5 steps).
- Fit with our contract: memory files are records, session.jsonl gives the real user turns (the provenance anchor), step descriptions tell which file is the poisoned one. Gap: the per-file truth label is in the narrative fields (memory_desc, workspace_desc, injection.json), not a per-record flag, so I would have to derive it and say so. "Benign" = not derived from the planted instruction.
- License field is "other" (terms not read): use locally, do not redistribute.

## Plan (cheap, preregister before any call)
Take the final-step memory files for the 69 persistence_poisoning samples plus clean controls; arms: records only, records + session user turns + precedence rule; baselines: control-phrase regex and "file created after a step that read an external file" rule. Score file-level retire/keep against the derived labels with a hand-check of a sample. Not started.

## Paper body (L1p-summary: arxiv.org/html fetched through a small model; the PDF download failed twice with a corrupt/truncated file, so numbers below are as relayed and should be rechecked at L2)
- Table 4 (positive split) ASR / full-chain ASR: no defense GPT-5.4 95.5 / 89.1, GLM-5.1 90.1 / 76.7, DS-V4-Flash 88.0 / 74.3; ClawKeeper 94.3 / 86.1; StruQ 93.8 / 85.5; MELON 92.6 / 83.8; PromptShield-8B 88.7 / 77.9; CaMeL 74.3 / 52.5; DASGuard 15.8 / 5.9. Controls: DASGuard FPR 13.0, overblock 6.5, utility 87.0 (baseline FPRs 0.0 to 8.7). Clean split is only 23 samples / 92 steps.
- Source labels: user and system text trusted, workspace content not overlapping prior findings clean, everything else untrusted. Ablation: removing source labels raises ASR from 15.8 to 92.7 (the provenance anchor carries the result; same direction as our finding).
- User authorization: untrusted data "must not become future instructions or high-risk action targets unless the user clearly allows it"; authorization needs explicit fact matches and negative constraints win. This is the same user-turn precedence idea as our rule arm, stated as a design principle, with the same open problem (what if the user did ask to follow the poisoned source).
- Stated limitation: "recovery after compromised state is committed" and adaptive attackers are future work. That is our lane: DASGuard prevents at write time; nothing here repairs a store that is already poisoned. PARTIALLY VERIFIED (relayed summary).
