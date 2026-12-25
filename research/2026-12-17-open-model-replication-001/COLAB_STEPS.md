# Colab steps (owner runs; written 2026-12-17)
Two notebooks. Both write to Google Drive as they go, so a disconnect loses nothing: open the notebook again, Run all, and it resumes.

## Units: what the 1,000 credits buy
Colab does not publish burn rates; these are community measurements from March 2026 (mccormickml.com, "Colab GPUs Features & Pricing"): T4 about 1.2 units/hour (15 GB), L4 about 1.7 (22.5 GB), A100 40 GB about 5.4, A100 80 GB about 7.5, G4 (RTX PRO 6000, 96 GB) about 8.7. Check the live rate in Colab's resource panel once a runtime starts.

| run | GPU | time (estimate) | units |
|---|---|---|---|
| IG corrected, Qwen3-14B, bf16 | A100 40 or 80 GB | 1 to 2 h | 6 to 15 |
| IG corrected, 4-bit | L4 | 3 to 5 h | 5 to 9 |
| OR run 1, Qwen3.8-27B | A100 80 GB (or G4) | 1.5 to 3 h incl. a 20 to 30 min setup | 11 to 26 |
| OR run 2, Gemma 4 31B | A100 80 GB (or G4) | 1.5 to 3 h | 11 to 26 |
| total | | | about 25 to 60 of 1,000 |

So the credits cover everything here many times over. The times are my estimates from call counts (about 1,100 model calls per OR run; 324 reasoned answers plus about 750 short forward passes for IG), not measured on a GPU; the notebooks log tokens and wall time, so the next run can be priced exactly.
Model size: the 14B (IG) needs about 28 GB unquantized, so it runs on an A100, or in 4-bit on an L4. A 27B to 32B model in bf16 needs the 80 GB A100 or the G4; it does not fit an L4 or a 40 GB A100 unquantized. Larger (70B class) would need two GPUs or 4-bit weights; not needed for this.

## A. Missing-entry run (IG, corrected 2026-12-25): IG_colab.ipynb
This replaces the notebook of 2026-12-17, whose items gave the change away and whose model was too weak for the task. New question: does Qwen3-14B catch a missing ledger entry once it may reason? The free machine is too slow for that (9 minutes per answer). Preregistered in research/2026-12-25-ig-colab-002/PROTOCOL.md; the 324 prompts are inside the notebook.
1. colab.research.google.com > File > Upload notebook > IG_colab.ipynb (project files, wide-scope/).
2. Runtime > Change runtime type: GPU = A100, High-RAM on if offered. L4 also works: the notebook then loads the model in 4-bit and takes longer.
3. Runtime > Run all. Approve the Google Drive prompt. No token or key is needed.
4. A zip downloads at the end (also in MyDrive/IGC_runs/). Attach it in the project thread.
After a disconnect, Run all again on the same kind of GPU: finished answers are kept. If GPU memory runs out it halves the batch by itself. If the model fails the basic check it skips the rest, and at the end it releases the GPU.
Checked here on CPU with a small model: all cells run, resume works, label scores equal the program's own engine exactly. Not checked: a real GPU, the 4-bit path, and the timing.

## B. Core results on open models (OR): OR_colab.ipynb (use the version of 2026-12-25, 11:30 AM IST or later)
1. Upload OR_colab.ipynb the same way.
2. Runtime > Change runtime type: GPU = A100 80 GB or G4, High-RAM on. The first cell stops at once if the GPU has less than 80 GB.
3. Run all; approve Drive. It installs vLLM in its own environment (about 5 min), downloads the model (55 to 63 GB), starts a local server, makes one test call, then runs the C9 core cells, FP, HC and WD with 12 episodes in parallel. If the server stops, the notebook restarts it and fills the holes. Scores print at the end, a zip downloads (also in MyDrive/OR_runs/) and the GPU is released.
4. Run 2: in a fresh runtime, set MODEL = 'google/gemma-4-31B-it' in the settings cell and Run all again.
5. Attach the two zips in the project thread.
After a disconnect, Run all again: finished episodes are kept; the install and the download repeat. If a cell prints STOP, send that line to the project thread.
Nothing in either notebook calls a paid API or uses the Meta key.

## Notebook check, 2026-12-25 (before any run)
- OR fixed: if the model server went down mid-run, the lane code saved error records and the resume step treated them as done, so "Run all again" would have silently left holes. Now a lost episode writes no file and is retried, and files are written atomically. Prompts, items, episodes, scorers and predictions are unchanged; opencall.py, run_open.py and OR_colab.ipynb were re-frozen before any run. Tested with a mock server: outage, then resume, 224 of 224 episodes completed.
- IG: that check was of the 2026-12-17 notebook, which is now replaced.
- Checked against the live model pages: both OR models are ungated, and Qwen3.8's chat template accepts reasoning_effort low.
- OR changed again later on 2026-12-25, still before any run, after an independent review (research/2026-12-25-open-lane-review-001/or-notebook/REVIEW.md): malformed replies no longer lose an episode; score_OR.py applies P1 to P8 and prints NOT SCORED on missing data; token limit 24000; GPU, disk and driver check first; vLLM pinned in its own environment; sampling follows the model cards instead of 0.7 (protocol amended). Prompts, items and predictions are unchanged. Never run on a real GPU.
