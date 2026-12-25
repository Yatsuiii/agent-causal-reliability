# Running IG on Kaggle (owner steps, about 10 minutes of clicking, then 1.5 to 2.5 hours of GPU)
1. Sign in at kaggle.com and verify your phone number (Settings > Phone verification). GPUs and internet in notebooks need it.
2. Create > New Notebook > File > Import Notebook, and upload IG_kaggle.ipynb (this folder, or the copy in the project files under wide-scope/). The 108 items are embedded; nothing else to upload.
3. In the right-hand panel, Session options: Accelerator = GPU T4 x2, Internet = On, Persistence = Files only.
4. Run All. The first cell installs bitsandbytes; the model (Qwen/Qwen2.5-7B-Instruct, ungated) downloads in a few minutes. Progress prints every 12 items.
5. When it finishes, download ig_results.json and ig_behaviour.json from the Output panel (/kaggle/working). ig_states.npz is optional (about 60 MB).
6. Put the two JSON files in this folder (or attach them in the thread) and a tick will score them against PROTOCOL.md and write OUTCOME.md.
Optional second family: add a Hugging Face token with Llama 3.1 access as a Kaggle secret, set MODEL_ID = 'meta-llama/Llama-3.1-8B-Instruct' in the settings cell, and run again (report only).
If it runs out of GPU memory: set STEER_SCALES = [2.0] and MAX_NEW = 160 in the settings cell.
Kaggle's free GPU quota is about 30 hours a week; this run uses 2 to 3.

Colab (added 2026-12-17): IG_colab.ipynb (built by build_notebook_colab.py from the frozen core and items, unchanged) runs the same thing on a Colab L4 and saves to Google Drive as it goes. Steps and unit estimates: research/2026-12-17-open-model-replication-001/COLAB_STEPS.md.

Scoring note (2026-12-19): when results arrive, report each probe next to the surface baselines in research/2026-12-19-ig-lexical-baseline-001/OUTCOME.md (G vs C best 0.583, V vs C best 0.847). This adds reporting only; PROTOCOL.md thresholds are unchanged.

Replaced 2026-12-25 by research/2026-12-25-ig-colab-002 (IG_colab.ipynb there and in the project files). The notebooks in this folder stay frozen and were never run.
