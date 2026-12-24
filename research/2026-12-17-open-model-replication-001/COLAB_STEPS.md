# Colab steps (owner runs; written 2026-12-17)
Two notebooks. Both write to Google Drive as they go, so a disconnect loses nothing: open the notebook again, Run all, and it resumes.

## Units: what the 1,000 credits buy
Colab does not publish burn rates; these are community measurements from March 2026 (mccormickml.com, "Colab GPUs Features & Pricing"): T4 about 1.2 units/hour (15 GB), L4 about 1.7 (22.5 GB), A100 40 GB about 5.4, A100 80 GB about 7.5, G4 (RTX PRO 6000, 96 GB) about 8.7. Check the live rate in Colab's resource panel once a runtime starts.

| run | GPU | time (estimate) | units |
|---|---|---|---|
| IG, preregistered (Qwen2.5-7B, 4-bit) | L4 | 1 to 2.5 h | 2 to 5 |
| IG, optional, same model unquantized (bf16; checks that 4-bit did not change the picture) | L4 | 1 to 2 h | 2 to 4 |
| OR run 1, Qwen3.8-27B | A100 80 GB (or G4) | 1.5 to 3 h incl. a 20 to 30 min setup | 11 to 26 |
| OR run 2, Gemma 4 31B | A100 80 GB (or G4) | 1.5 to 3 h | 11 to 26 |
| total | | | about 25 to 60 of 1,000 |

So the credits cover everything here many times over. The times are my estimates from call counts (about 1,100 model calls per OR run, 216 generations plus 108 forward passes for IG), not measured on a GPU; the notebooks log tokens and wall time, so the next run can be priced exactly.
Model size: a 7B (IG) fits an L4 easily. A 27B to 32B model in bf16 needs the 80 GB A100 or the G4; it does not fit an L4 or a 40 GB A100 unquantized. Larger (70B class) would need two GPUs or 4-bit weights; not needed for this.

## A. Inside-the-model run (IG): IG_colab.ipynb
**Hold this one (2026-12-25); run section B first.** Three reasons: (1) its gap views still contain other hints that something changed, so a probe success would be ambiguous; (2) Qwen2.5-7B called the stale memory SUPPORTED in 3 of 4 development cases even with the patch in view, so its P0 gate would probably fail; (3) the same questions were answered on Qwen3-14B with cleaned items on this project's own machine, free (research/2026-12-25-ig-local-001/OUTCOME.md). The notebook and its freeze are unchanged. OR is the better use of the Colab units: it covers full generation with reasoning on larger models, which the local machine cannot do at that size.

1. colab.research.google.com > File > Upload notebook > IG_colab.ipynb (project files, wide-scope/). The 108 items are inside it.
2. Runtime > Change runtime type: GPU = L4, High-RAM on if offered. Save.
3. Runtime > Run all. Approve the Google Drive prompt (first code cell). The model (Qwen/Qwen2.5-7B-Instruct, ungated, no token needed) downloads in a few minutes; progress prints every 12 items.
4. When it ends, ig_results.json and ig_behaviour.json download to your computer (they also stay in MyDrive/IG_runs/Qwen2.5-7B-Instruct-nf4/). Attach the two files in the project thread; a tick scores them against PROTOCOL.md.
Optional, report only: set QUANT = False in the settings cell (runs bf16 on the same L4; outputs go to a separate -bf16 folder). For Llama 3.1 8B add an HF_TOKEN secret (key icon on the left, with Llama access) and set MODEL_ID = 'meta-llama/Llama-3.1-8B-Instruct'.
If it runs out of GPU memory: STEER_SCALES = [2.0] and MAX_NEW = 160.

## B. Core results on open models (OR): OR_colab.ipynb
1. Upload OR_colab.ipynb the same way.
2. Runtime > Change runtime type: GPU = A100 (80 GB if offered) or G4, High-RAM on.
3. Run all; approve Drive. It installs vLLM (about 5 min), downloads the model (about 55 GB) and starts a local server, makes one test call, then runs the C9 core cells, FP, HC and WD with 12 episodes in parallel. Scores print at the end and a zip downloads (also in MyDrive/OR_runs/).
4. Run 2: in a fresh runtime, set MODEL = 'google/gemma-4-31B-it' in the settings cell and Run all again.
5. Attach the two zips in the project thread.
If the server cell fails on memory: set MAX_MODEL_LEN = 32768 and WORKERS = 6. If it fails on a 40 GB A100: that GPU is too small for these models; switch to A100 80 GB or G4.
Nothing in either notebook calls a paid API or uses the Meta key.

## Notebook check, 2026-12-25 (before any run)
- OR fixed: if the model server went down mid-run, the lane code saved error records and the resume step treated them as done, so "Run all again" would have silently left holes. Now a lost episode writes no file and is retried, and files are written atomically. Prompts, items, episodes, scorers and predictions are unchanged; opencall.py, run_open.py and OR_colab.ipynb were re-frozen before any run. Tested with a mock server: outage, then resume, 224 of 224 episodes completed.
- IG: no code error found. Two reading cautions, reported beside the frozen thresholds and not changing them: the best layer is the maximum over 29 layers and is picked on all cases including the steering test cases, and the steering vector is added at every token position, not only the last.
- Checked against the live model pages: both OR models are ungated, and Qwen3.8's chat template accepts reasoning_effort low.
