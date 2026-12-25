# Review of OR_colab.ipynb (2026-12-25)
Reviewer: a separate Claude session, not human. No GPU, no Colab and no vLLM was run. Sources: Hugging Face model files, vLLM v0.35.0 source, docs and recipes, PyPI, Colab's published package list, all read 2026-12-25. Local tests used a mock server and the stored Meta runs.
Fixes: `python3 suggested_patch.py ../../2026-12-17-open-model-replication-001 <new dir>` writes corrected opencall.py, run_open.py, score_OR.py (new), PROTOCOL.md, build_notebook_open.py, cells.json and a ready OR_colab.ipynb. Nothing frozen was edited. Copy them in, commit, rebuild and re-freeze before the run. The builder embeds from git HEAD, so commit first. FREEZE.sha256 and COLAB_STEPS.md need updating too.

## Must fix
### 1. One malformed reply loses an episode, or a whole lane's scores
Evidence: `a.get("args") or {}` then `.get` in fp_env.py and wd.py raises when args is a string, and `finish(memory_note)` invites `"args": "my note"`. With a mock server that answers this way, the current runner lost 92 of 224 episodes, printed FAILED lines and exited 0. score_SM.py died with KeyError 0 when `verdicts` was an object. By reading, score_FP.py also dies on a list or a non-numeric value in `corrections`.
Fix: shape check in opencall.parse_json and in the SM branch of run_open.py. Same mock after the patch: 224 of 224, all scorers ran.

### 2. No scorer applies P1 to P8, and no-data output reads as success
Evidence: run_open.py runs only the four old scorers. score_SM.py prints its own P1 to P5 (its P4 is SHVC, not the cap; its P5 is the cap) and with no files prints "P5 ... True". P6 as counts is 0 >= 0 with no data. P5 to P8, the 10 percent unparsed rule and the P2 gate are coded nowhere.
Fix: score_OR.py. Missing files or more than 10 percent unparsed print NOT SCORED; a failed gate prints NOT READ. On the stored Meta runs it returns every bracketed reference tested: Spark 1.3 P5 to P8 (12/12, 11 vs 1, 15/48, 7 and 1) and Ember P1 to P8 (12/12, 24/24, 24/24, 0, 12/12, 12 vs 12, 19/48, 5 and 0). With no data all eight are NOT SCORED.

### 3. The token limit cuts off self-diagnoses, and that favours P6
Evidence: MAX_TOKENS is 12000. In meta_spend.jsonl, 4 Ember FP-diag calls on subtle episodes used 12,915 to 34,493 tokens, and one auditor call 23,543. A cut-off reasoning answer has empty content; score_FP.py counts it as "flags nothing". A cut-off HC note becomes an empty note that all later hops inherit. The finish reason is never saved. How long Qwen's answers are is UNKNOWN.
Fix: MAX_TOKENS 24000, MAX_MODEL_LEN 49152; finish reason stored per call and cut-off answers listed in scores.txt; empty-note hops count as unparsed.

### 4. A 40 GB A100 is found out only after the install and the download
Evidence: weights are 55.6 GB (Qwen) and 62.6 GB (Gemma). The notebook asks for "A100" and prints the memory but does not check it.
Fix: cell 1 stops below 78,000 MiB, below 95 GB of free disk, or on a driver older than 580. vLLM's docs say releases after 0.32.0 are CUDA 13 builds that need a CUDA 13 driver; Colab's package list shows CUDA 13.0 and cuda-compat 580.196, the live host driver is UNKNOWN.

### 5. A dead or stuck server keeps the paid GPU busy and leaves holes with exit code 0
Evidence: each queued episode retries for 150 s: 224 / 12 x 150 s is about 47 minutes. A stuck server costs 5 x 1800 s per episode. HTTP 400 returns None, which the lanes save as a finished record that resume skips.
Fix: once the server is gone, or after three 40-minute timeouts in a row, all queued episodes stop; the notebook restarts the server and reruns the holes, up to three passes; 400 writes no file. Mock: server killed at call 900, runner stopped with exit 4, the next pass completed 224 of 224.

### 6. vLLM is unpinned and installed over Colab's own packages
Evidence: `pip install -U vllm` gives 0.35.0 (2026-12-08), which pins torch 2.14.0, torchvision 0.29.2 and torchaudio 2.11.1; Colab's list has 2.14.1, 0.29.1, 2.11.0. vLLM's docs ask for a fresh environment. No kernel restart is needed either way, because vLLM runs in its own process.
Fix: a uv environment in /content/venv with vllm==0.35.0 (the dependency set resolves for Python 3.13), with PYTHONPATH and MPLBACKEND cleared, and a check that torch sees the GPU before the download.

## Should fix (all in the patch)
7. Sampling: both cards say temperature 1.0 with top_p 0.95 (top_k 20 for Qwen thinking, 64 for Gemma). The notebook sends 0.7, and vLLM silently adds the card's top_p and top_k. The patch sends the card's values and amends PROTOCOL.md. Keeping 0.7 is defensible for likeness to the Meta runs, but then the protocol must state top_p and top_k.
8. Qwen history: the lanes do not send past reasoning, and the template then writes an empty think block into every earlier turn (rendered and confirmed). FP and WD would show the model a history of itself not thinking. Fix: `'preserve_thinking': False`, which leaves the blocks out.
9. Download is separate, revision-pinned and retried 8 times. Hugging Face returned HTTP 429 to this machine without a login; shared Colab addresses may see the same. The one-hour start limit no longer includes the download.
10. Code is unpacked from the notebook every time. Before, an old or half-unpacked copy on Drive was reused. A settings stamp refuses to mix episodes made with different settings.
11. Gemma gets `--reasoning-parser gemma4`. Its template already closes an empty thought block with thinking off, so this only guards against stray thought text in the handoff notes.
12. The pack cell crashed if run without a server log. The GPU is released at the end (RELEASE_GPU).

## Checked, no change needed
vLLM 0.35.0 has both architectures and the qwen3 parser. `reasoning_effort` inside chat_template_kwargs reaches the template (a None default does not overwrite it). No tool-call parser is needed: the lanes use plain JSON. Cache per token by arithmetic: Qwen about 64 KiB; Gemma about 80 KiB plus roughly 0.8 GiB per episode for its sliding layers. On 80 GB at 0.92, Gemma has about 13 GiB, so 12 episodes may queue but should not fail. Longest SM prompt 9,745 characters. Embedded files equal the repo's.

## Known harness defects
- WD: 'wrong' counts only the old value, so invented values pass. score_OR.py prints a second count with them as wrong; on the Meta X weak and strong cells the episode counts do not change. Read P8 beside it.
- WD arm X offers a lookup that is refused. Kept for identity with the Meta runs and counted (tried in 11 of 16 Spark and 16 of 16 Ember X weak and strong episodes). P8 is "same direction or not", not evidence that symptoms go unnoticed.
- FP uses real-looking rates: P6 cannot separate recall from auditing, as the protocol says.
- P4 is 0 by construction in three cells; only SHTG can fail it.

## Lost on a disconnect
Kept on Drive: every finished episode, scores, token log. Lost: up to 12 running episodes, the last seconds of Drive's delayed upload, the vLLM log, the environment and the model (install and download again). Each model has its own run folders, so the two runs do not mix.

## Not tested
A real GPU, the vLLM install, server start and warm-up, real Drive behaviour, GPU release, speed, answer length, and how often these models break the JSON format. The new install, download, server, test-call and run cells were only compiled; cells 0, 1 and 6 ran with stubs. The timeout branch was not triggered. The patched builder ran with git replaced by a stub.
