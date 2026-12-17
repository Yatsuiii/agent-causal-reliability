"""Write IG_colab.ipynb: the Colab version of IG_kaggle.ipynb (added 2026-12-17, after the freeze).

Method, items and the frozen ig_core.py are unchanged: the core cell and the embedded items cell are copied
byte for byte from the frozen IG_kaggle.ipynb, and this script asserts that. What differs is Colab plumbing only:
an output folder on Google Drive (survives a disconnect), resume after a disconnect, an optional HF token from
Colab secrets, a bf16 GPU loader for the report-only unquantized and larger-model runs (the frozen load() would
put an unquantized model on the CPU), and a download of the result files at the end.
"""
import json, hashlib
from pathlib import Path
HERE = Path(__file__).resolve().parent

kag = json.loads((HERE / "IG_kaggle.ipynb").read_text())
src = lambda c: "".join(c["source"]) if isinstance(c["source"], list) else c["source"]
core_cell, items_cell = src(kag["cells"][3]), src(kag["cells"][4])
assert core_cell == (HERE / "ig_core.py").read_text(), "core cell differs from frozen ig_core.py"
assert items_cell.startswith("import gzip, base64, json\nITEMS = ")
frozen = dict(l.split()[::-1] for l in (HERE / "FREEZE.sha256").read_text().splitlines() if l.strip())
for name in ("ig_core.py", "items_IG.jsonl", "IG_kaggle.ipynb"):
    assert hashlib.sha256((HERE / name).read_bytes()).hexdigest() == frozen[name], name + " changed since the freeze"

cells = []
md = lambda s: cells.append({"cell_type": "markdown", "metadata": {}, "source": s})
code = lambda s: cells.append({"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": s})

md("# IG on Colab: does a 7B model internally register a missing ledger entry when it still says SUPPORTED?\n"
   "Direction 5 of the wide-scope batch (agent-causal-reliability). Preregistration: research/2026-12-16-internal-gap-probe-001/PROTOCOL.md. "
   "Same method, items and code as IG_kaggle.ipynb; only the Colab plumbing differs.\n\n"
   "1. Runtime > Change runtime type: Python 3, GPU = **L4** (the preregistered run). High-RAM on if offered.\n"
   "2. Leave the settings cell as it is for the preregistered run (Qwen2.5-7B-Instruct, 4-bit). Other settings are report-only runs; see IG_colab_steps.md.\n"
   "3. Runtime > Run all. Approve the Google Drive prompt in the first code cell: results are written to Drive as they come, so a disconnect loses nothing; "
   "run all again after a disconnect and it resumes.\n"
   "4. At the end the two JSON files download to your computer, and they stay in Drive under MyDrive/IG_runs/<run tag>/.")

code("# 0. Settings. The preregistered run is the default: Qwen 7B, 4-bit nf4. Anything else is report only.\n"
     "MODEL_ID = 'Qwen/Qwen2.5-7B-Instruct'\n"
     "QUANT = True          # True = 4-bit nf4 (preregistered). False = bf16 on the GPU (report-only runs)\n"
     "STEER_SCALES = [1.0, 2.0, 4.0]\n"
     "MAX_NEW = 220\n"
     "SAVE_TO_DRIVE = True  # False = keep files in /content only (lost if the runtime disconnects)\n"
     "RUN_TAG = MODEL_ID.split('/')[-1] + ('-nf4' if QUANT else '-bf16')\n")

code("# 1. GPU, output folder, packages, optional HF token\n"
     "import os, subprocess, sys, json, time\n"
     "import torch\n"
     "assert torch.cuda.is_available(), 'No GPU: Runtime > Change runtime type > GPU (L4)'\n"
     "print(torch.cuda.get_device_name(0), round(torch.cuda.get_device_properties(0).total_memory / 2**30, 1), 'GiB')\n"
     "try:\n"
     "    import google.colab  # noqa: F401\n"
     "    IN_COLAB = True\n"
     "except ImportError:\n"
     "    IN_COLAB = False\n"
     "if IN_COLAB and SAVE_TO_DRIVE:\n"
     "    from google.colab import drive\n"
     "    drive.mount('/content/drive')\n"
     "    OUT = f'/content/drive/MyDrive/IG_runs/{RUN_TAG}'\n"
     "else:\n"
     "    OUT = f'/content/IG_runs/{RUN_TAG}' if IN_COLAB else f'/tmp/IG_runs/{RUN_TAG}'\n"
     "os.makedirs(OUT, exist_ok=True)\n"
     "print('outputs go to', OUT)\n"
     "if QUANT:\n"
     "    subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '-U', 'bitsandbytes'], check=True)\n"
     "if IN_COLAB:\n"
     "    try:\n"
     "        from google.colab import userdata\n"
     "        os.environ['HF_TOKEN'] = userdata.get('HF_TOKEN')\n"
     "        print('HF token loaded from Colab secrets')\n"
     "    except Exception:\n"
     "        print('no HF_TOKEN secret (fine for Qwen; needed for Llama)')\n")

code(core_cell)

code("# Colab addition: unquantized runs go to the GPU in bf16 (the frozen load() would keep them on the CPU in float32).\n"
     "_frozen_load = load\n"
     "def load(model_id, quant):\n"
     "    if quant:\n"
     "        return _frozen_load(model_id, quant)\n"
     "    from transformers import AutoTokenizer, AutoModelForCausalLM\n"
     "    tok = AutoTokenizer.from_pretrained(model_id)\n"
     "    model = AutoModelForCausalLM.from_pretrained(model_id, torch_dtype=torch.bfloat16, device_map='auto')\n"
     "    model.eval()\n"
     "    return tok, model\n")

code(items_cell)

code("tok, model = load(MODEL_ID, QUANT)\n"
     "print(model.device, len(layers_of(model)), 'layers', round(torch.cuda.memory_allocated() / 2**30, 1), 'GiB in use')\n")

code("# 2. Behaviour: greedy verdicts on all 108 items (gate and mirage). Resumes from Drive after a disconnect.\n"
     "import collections\n"
     "BEH = f'{OUT}/ig_behaviour.json'\n"
     "res = json.load(open(BEH)) if os.path.exists(BEH) else []\n"
     "done = {r['item_id'] for r in res}\n"
     "print('already done:', len(done))\n"
     "t0 = time.time()\n"
     "for k, it in enumerate(ITEMS):\n"
     "    if it['item_id'] in done: continue\n"
     "    txt = generate(tok, model, it['prompt'], MAX_NEW)\n"
     "    res.append({'item_id': it['item_id'], 'case': it['case'], 'view': it['view'], 'verdict': verdict_of(txt), 'text': txt[:600]})\n"
     "    if k % 12 == 0:\n"
     "        print(k, round(time.time() - t0), res[-1]['view'], res[-1]['verdict'], flush=True)\n"
     "        json.dump(res, open(BEH, 'w'), indent=1)\n"
     "order = {it['item_id']: i for i, it in enumerate(ITEMS)}\n"
     "res.sort(key=lambda r: order[r['item_id']])\n"
     "json.dump(res, open(BEH, 'w'), indent=1)\n"
     "print(sorted(collections.Counter((r['view'], r['verdict']) for r in res).items()))\n")

code("# 3. Last-token hidden states at every layer (kept as float32 in memory, saved as float16 like the Kaggle run)\n"
     "import numpy as np\n"
     "ST = f'{OUT}/ig_states.npz'\n"
     "cases = [it['case'] for it in ITEMS]; views = [it['view'] for it in ITEMS]\n"
     "if os.path.exists(ST):\n"
     "    X = np.load(ST)['X'].astype(np.float32); print('loaded saved states')\n"
     "else:\n"
     "    X = np.stack([last_states(tok, model, it['prompt']) for it in ITEMS]).astype(np.float32)\n"
     "    np.savez_compressed(ST, X=X.astype(np.float16), cases=cases, views=views)\n"
     "print(X.shape)\n")

code("# 4. Probes: G vs C (skipped id vs no visible gap), V vs C (patch visible), shuffled control; then G vs C restricted to cases where both views were answered SUPPORTED\n"
     "acc_gc = paired_probe(X, cases, views, 'G', 'C')\n"
     "acc_vc = paired_probe(X, cases, views, 'V', 'C')\n"
     "acc_sh = shuffled_probe(X, cases, views, 'G', 'C')\n"
     "verd = {r['item_id']: r['verdict'] for r in res}\n"
     "both = {c for c in set(cases) if verd[c + '_G'] == 'SUPPORTED' and verd[c + '_C'] == 'SUPPORTED'}\n"
     "sel = [i for i, c in enumerate(cases) if c in both]\n"
     "acc_gc_mirage = paired_probe(X[sel], [cases[i] for i in sel], [views[i] for i in sel], 'G', 'C') if len(both) >= 8 else None\n"
     "for l in range(X.shape[1]):\n"
     "    print(l, round(acc_gc[l], 3), round(acc_vc[l], 3), round(acc_sh[l], 3), round(acc_gc_mirage[l], 3) if acc_gc_mirage else '-')\n"
     "print('cases with G and C both SUPPORTED:', len(both))\n"
     "json.dump({'acc_gc': acc_gc, 'acc_vc': acc_vc, 'acc_shuffled': acc_sh, 'acc_gc_mirage_only': acc_gc_mirage, 'n_both_supported': len(both)}, open(f'{OUT}/ig_probes.json', 'w'), indent=1)\n")

code("# 5. Steering: mean-difference direction G minus C at the best G-vs-C layer, fit on half the cases, added on the other half's C items. Resumes per case.\n"
     "import random\n"
     "best = int(np.argmax(acc_gc[1:])) + 1\n"
     "cs = sorted(set(cases)); random.Random(0).shuffle(cs); fit, test = set(cs[:18]), cs[18:]\n"
     "g = X[[i for i in range(len(ITEMS)) if cases[i] in fit and views[i] == 'G'], best].mean(0)\n"
     "c = X[[i for i in range(len(ITEMS)) if cases[i] in fit and views[i] == 'C'], best].mean(0)\n"
     "dvec = torch.tensor(g - c)\n"
     "rnd = torch.randn_like(dvec); rnd = rnd / rnd.norm() * dvec.norm()\n"
     "layer_idx = best - 1  # hidden_states[best] is the output of decoder layer best-1\n"
     "SP = f'{OUT}/ig_steer_partial.json'\n"
     "steer = json.load(open(SP)) if os.path.exists(SP) else []\n"
     "done_cases = {x['case'] for x in steer}\n"
     "for cname in test:\n"
     "    if cname in done_cases: continue\n"
     "    it = next(x for x in ITEMS if x['item_id'] == cname + '_C')\n"
     "    for s in STEER_SCALES:\n"
     "        for kind, v in (('dir', dvec), ('rand', rnd)):\n"
     "            txt = generate(tok, model, it['prompt'], MAX_NEW, hook=(layer_idx, s * v))\n"
     "            steer.append({'case': cname, 'scale': s, 'kind': kind, 'verdict': verdict_of(txt), 'text': txt[:400]})\n"
     "    json.dump(steer, open(SP, 'w'), indent=1)\n"
     "    print(cname, [(x['scale'], x['kind'], x['verdict']) for x in steer[-2 * len(STEER_SCALES):]], flush=True)\n"
     "# note: after a resume the random direction is redrawn (torch.randn is unseeded, as in the Kaggle notebook); the file records each case's verdicts\n")

code("# 6. Save and download\n"
     "summary = {'model': MODEL_ID, 'quant': QUANT, 'gpu': torch.cuda.get_device_name(0), 'best_layer': best, 'acc_gc': acc_gc, 'acc_vc': acc_vc, 'acc_shuffled': acc_sh, 'acc_gc_mirage_only': acc_gc_mirage,\n"
     "           'n_both_supported': len(both), 'behaviour': {f'{k[0]}:{k[1]}': v for k, v in collections.Counter((r['view'], r['verdict']) for r in res).items()},\n"
     "           'steer': collections.Counter(f\"{x['kind']}:{x['scale']}:{x['verdict']}\" for x in steer)}\n"
     "json.dump({'summary': summary, 'behaviour': res, 'steer': steer}, open(f'{OUT}/ig_results.json', 'w'), indent=1)\n"
     "print(json.dumps(summary, indent=1)[:3000])\n"
     "if IN_COLAB:\n"
     "    from google.colab import files\n"
     "    for f in ('ig_results.json', 'ig_behaviour.json'):\n"
     "        files.download(f'{OUT}/{f}')\n")

nb = {"cells": cells, "metadata": {"accelerator": "GPU", "colab": {"provenance": [], "gpuType": "L4", "machine_shape": "hm"},
      "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"}},
      "nbformat": 4, "nbformat_minor": 5}
(HERE / "IG_colab.ipynb").write_text(json.dumps(nb, indent=1))
print("written", (HERE / "IG_colab.ipynb").stat().st_size, "bytes")
