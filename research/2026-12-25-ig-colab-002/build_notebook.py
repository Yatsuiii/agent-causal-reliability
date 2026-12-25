"""Write IG_colab.ipynb from igc_core.py and items_IGC.jsonl. Usage: python3 build_notebook.py"""
import base64, gzip, json
from pathlib import Path
HERE = Path(__file__).resolve().parent; cells = []
md = lambda s: cells.append({"cell_type": "markdown", "metadata": {}, "source": s})
code = lambda s: cells.append({"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": s})
md("# Does a reasoning model act on a missing ledger entry? (IG, corrected version of 2026-12-25)\n"
   "Preregistration: research/2026-12-25-ig-colab-002/PROTOCOL.md. This replaces the notebook of 2026-12-17.\n\n"
   "1. Runtime > Change runtime type: GPU = **A100** (L4 also works, with a 4-bit model and a longer run). High-RAM on if offered.\n"
   "2. Runtime > Run all, and approve the Google Drive prompt.\n"
   "3. Results are saved to Drive after every step. After a disconnect, Run all again: it continues where it stopped, on the same kind of GPU (A100 or L4). Each new session downloads the model again.\n"
   "4. At the end a zip downloads (it is also in Drive, under IGC_runs) and the GPU is released. Attach the zip in the project thread.\n\n"
   "No API key is used and nothing is paid for except Colab units.")
code("# 0. Settings. Leave them for the preregistered run.\nMODEL_ID = 'Qwen/Qwen3-14B'\nQUANT = 'auto'        # auto: bf16 with 38 GB of GPU memory or more, else 4-bit\nBATCH = 'auto'        # answers written at the same time; halved automatically if memory runs out\nMAX_NEW = 4096\nN_CASES = 36\nSAVE_TO_DRIVE = True\n")
code("# 1. GPU, output folder, packages\nimport os, subprocess, sys, json, shutil, time\nos.environ.setdefault('PYTORCH_CUDA_ALLOC_CONF', 'expandable_segments:True')\nimport torch\nDEV = os.environ.get('IGC_TEST_DEVICE', 'cuda')\n"
     "if DEV == 'cuda':\n    assert torch.cuda.is_available(), 'No GPU: Runtime > Change runtime type > A100 or L4'\n    GB = torch.cuda.get_device_properties(0).total_memory / 2**30; GPU = torch.cuda.get_device_name(0)\nelse:\n    GB, GPU = 0, 'cpu test'\n"
     "quant = (GB < 38 and DEV == 'cuda') if QUANT == 'auto' else bool(QUANT)\nbatch = (18 if GB >= 70 else 6) if BATCH == 'auto' else int(BATCH)\nprint(GPU, round(GB, 1), 'GiB, 4-bit' if quant else 'GiB, bf16', 'batch', batch)\n"
     "try:\n    import google.colab  # noqa: F401\n    IN_COLAB = True\nexcept ImportError:\n    IN_COLAB = False\n"
     "TAG = MODEL_ID.split('/')[-1] + ('-nf4' if quant else '-bf16')\nROOT = os.environ.get('IGC_TEST_OUT', '/content/IGC_runs')\n"
     "if IN_COLAB and SAVE_TO_DRIVE:\n    from google.colab import drive\n    drive.mount('/content/drive'); ROOT = '/content/drive/MyDrive/IGC_runs'\n"
     "OUT = f'{ROOT}/{TAG}'; os.makedirs(OUT, exist_ok=True); print('outputs go to', OUT)\n"
     "subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'transformers>=4.51', 'accelerate'] + (['bitsandbytes'] if quant else []), check=True) if DEV == 'cuda' else None\n"
     "import transformers\nopen(f'{OUT}/setup.jsonl', 'a').write(json.dumps(dict(time=time.strftime('%F %T'), model=MODEL_ID, quant=quant, gpu=GPU, torch=torch.__version__, transformers=transformers.__version__, max_new=MAX_NEW, batch=batch, n_cases=N_CASES)) + '\\n')\n")
code((HERE / "igc_core.py").read_text())
blob = base64.b64encode(gzip.compress((HERE / "items_IGC.jsonl").read_bytes(), 9, mtime=0)).decode()
code("import gzip, base64, json\nITEMS = [json.loads(l) for l in gzip.decompress(base64.b64decode('" + blob + "')).decode().splitlines()]\nCASES = sorted({x['case'] for x in ITEMS})[:N_CASES]\nITEMS = [x for x in ITEMS if x['case'] in CASES]\nprint(len(ITEMS), 'prompts,', len(CASES), 'cases')\n")
code("# 2. Load the model\nb = Bench(MODEL_ID, quant, DEV, MAX_NEW)\nprint(len(b.layers), 'layers, reasoning switch:', b.thinks)\n")
code("# 3. Immediate answers and internal states\nrun_immediate(b, ITEMS, OUT)\nPR = probe(OUT, CASES); json.dump(PR, open(f'{OUT}/probe.json', 'w'), indent=1); print({k: v for k, v in PR.items() if k != 'acc'})\n")
code("# 4. Steering at the last token\nrun_steer(b, ITEMS, OUT)\n")
code("# 5. Answers after reasoning (the long part)\nORDER = ['sV', 'aV', 'sG', 'nG', 'yG', 'yT', 'wE', 'yC', 'sC']\nLONG = sorted(ITEMS, key=lambda x: (ORDER.index(x['cell']), x['case']))\nrun_reason(b, [x for x in LONG if x['cell'] in ('sV', 'aV')], OUT, batch)\nif think_gate(OUT) or DEV != 'cuda':\n    run_reason(b, LONG, OUT, batch)\nelse:\n    print('The model does not pass the basic check after reasoning, so the rest is skipped (PROTOCOL.md).')\n")
code("# 6. Score, pack, download\nS = score(OUT); json.dump(S, open(f'{OUT}/score.json', 'w'), indent=1)\n"
     "tmp = f'/tmp/IGC_{TAG}'; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)\nfor f in ('setup.jsonl', 'immediate.jsonl', 'reason.jsonl', 'steer.jsonl', 'steer_info.json', 'probe.json', 'score.json'):\n    if os.path.exists(f'{OUT}/{f}'): shutil.copy(f'{OUT}/{f}', tmp)\n"
     "z = shutil.make_archive(f'/tmp/IGC_{TAG}', 'zip', tmp); shutil.copy(z, OUT); print('packed', z)\nif IN_COLAB:\n    from google.colab import files\n    files.download(z)\n    time.sleep(60)\n    if SAVE_TO_DRIVE: drive.flush_and_unmount()\n    from google.colab import runtime\n    runtime.unassign()  # stop paying for the GPU\n")
nb = {"cells": cells, "metadata": {"accelerator": "GPU", "colab": {"provenance": [], "gpuType": "A100", "machine_shape": "hm"}, "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 4}
(HERE / "IG_colab.ipynb").write_text(json.dumps(nb, indent=1)); print((HERE / "IG_colab.ipynb").stat().st_size, "bytes")
