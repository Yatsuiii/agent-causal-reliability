"""Write OR_colab.ipynb: reruns the C9 core cells and the FP, HC, WD lanes on an open model (vLLM on a Colab GPU).
The needed files are taken from git HEAD (so only committed, frozen versions go in), packed as tar.gz and embedded,
so the owner uploads nothing but the notebook. Run from the repo root or anywhere inside it."""
import io, json, gzip, base64, tarfile, subprocess
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = Path(subprocess.check_output(["git", "rev-parse", "--show-toplevel"], cwd=HERE, text=True).strip())
PATHS = ["research/2026-11-07-eal-repair-001/run.py", "research/wide_lib/metacall.py",
         "research/2026-12-12-second-model-package-001", "research/2026-12-16-fault-propagation-001",
         "research/2026-12-16-handoff-chain-001", "research/2026-12-16-world-drift-001",
         "research/2026-12-17-open-model-replication-001/opencall.py", "research/2026-12-17-open-model-replication-001/run_open.py",
         "research/2026-12-17-open-model-replication-001/PROTOCOL.md"]
tar_bytes = subprocess.check_output(["git", "archive", "--format=tar", "HEAD"] + PATHS, cwd=ROOT)
# drop earlier Meta run outputs and logs: the notebook only needs code, items and scorers
src = tarfile.open(fileobj=io.BytesIO(tar_bytes)); buf = io.BytesIO(); dst = tarfile.open(fileobj=buf, mode="w")
kept = 0
for m in src.getmembers():
    if "/runs/" in m.name or "/pilot/" in m.name or m.name.endswith(".log"):
        continue
    dst.addfile(m, src.extractfile(m) if m.isfile() else None); kept += m.isfile()
dst.close()
blob = base64.b64encode(gzip.compress(buf.getvalue(), 9)).decode()
commit = subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, text=True).strip()

cells = []
md = lambda s: cells.append({"cell_type": "markdown", "metadata": {}, "source": s})
code = lambda s: cells.append({"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": s})

md("# OR on Colab: the core results on an open (non-Meta) model\n"
   "Reruns, with byte-identical prompts, the C9 core cells (stale-memory mirage, true and false typed 'none', contradicting total, code-side cap; 96 items) "
   "and three wide-scope lanes (FP fault propagation with self vs fresh auditor, HC handoff chains, WD world drift) on an open model served by vLLM on this GPU. "
   "Preregistration: research/2026-12-17-open-model-replication-001/PROTOCOL.md (embedded below, from commit " + commit + ").\n\n"
   "1. Runtime > Change runtime type: GPU = **A100** (pick the 80 GB one if offered) or **G4**. High-RAM on.\n"
   "2. Run 1 is the default settings cell (Qwen3.8-27B). For run 2, change MODEL to the Gemma line in the settings cell and Run all again in a fresh runtime.\n"
   "3. Runtime > Run all, and approve the Google Drive prompt. Everything is written to Drive as it goes; after a disconnect, Run all again and it resumes.\n"
   "4. At the end a zip downloads (also kept in MyDrive/OR_runs/). Attach it in the project thread.")

code("# 0. Settings\n"
     "MODEL = 'Qwen/Qwen3.8-27B'          # run 1. Run 2: 'google/gemma-4-31B-it'\n"
     "LANES = 'SM,FP,HC,WD'               # SM = the C9 core cells\n"
     "WORKERS = 12                        # parallel episodes; lower to 6 if the server log shows memory pressure\n"
     "MAX_MODEL_LEN = 65536\n"
     "MAX_TOKENS = 12000\n"
     "PRESETS = {\n"
     "    'Qwen/Qwen3.8-27B':     dict(name='qwen3.8-27b', kwargs={'reasoning_effort': 'low'}, args=['--reasoning-parser', 'qwen3']),\n"
     "    'google/gemma-4-31B-it': dict(name='gemma-4-31b-it', kwargs={}, args=[]),  # thinking off (Gemma 4 default)\n"
     "}\n"
     "P = PRESETS[MODEL]\n")

code("# 1. GPU, Drive, files\n"
     "import os, sys, json, time, subprocess, gzip, base64, tarfile, io, shutil\n"
     "print(subprocess.run(['nvidia-smi', '--query-gpu=name,memory.total', '--format=csv'], capture_output=True, text=True).stdout)\n"
     "from google.colab import drive\n"
     "drive.mount('/content/drive')\n"
     "BASE = '/content/drive/MyDrive/OR_runs'\n"
     "WORK = BASE + '/acr'\n"
     "BLOB = '" + blob + "'\n"
     "if not os.path.exists(WORK + '/research/2026-12-17-open-model-replication-001/run_open.py'):\n"
     "    os.makedirs(WORK, exist_ok=True)\n"
     "    tarfile.open(fileobj=io.BytesIO(gzip.decompress(base64.b64decode(BLOB)))).extractall(WORK)\n"
     "    print('files unpacked to', WORK)\n"
     "else:\n"
     "    print('resuming in', WORK)\n"
     "OR = WORK + '/research/2026-12-17-open-model-replication-001'\n")

code("# 2. Install vLLM (about 5 minutes)\n"
     "subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '-U', 'vllm'], check=True)\n"
     "print(subprocess.run([sys.executable, '-c', 'import vllm, transformers; print(vllm.__version__, transformers.__version__)'], capture_output=True, text=True).stdout)\n")

code("# 3. Start the model server (download about 55 to 65 GB, then load; 10 to 25 minutes)\n"
     "import urllib.request\n"
     "log = open('/content/vllm.log', 'w')\n"
     "cmd = ['vllm', 'serve', MODEL, '--served-model-name', P['name'], '--max-model-len', str(MAX_MODEL_LEN),\n"
     "       '--gpu-memory-utilization', '0.92', '--enable-prefix-caching', '--port', '8000'] + P['args']\n"
     "server = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT)\n"
     "t0 = time.time()\n"
     "while True:\n"
     "    try:\n"
     "        urllib.request.urlopen('http://localhost:8000/v1/models', timeout=5); break\n"
     "    except Exception:\n"
     "        if server.poll() is not None:\n"
     "            print(open('/content/vllm.log').read()[-4000:]); raise SystemExit('server stopped; see the log above')\n"
     "        if time.time() - t0 > 3600: raise SystemExit('server not up after an hour')\n"
     "        time.sleep(20); print('waiting for the server,', round((time.time() - t0) / 60), 'min', flush=True)\n"
     "print('server up after', round((time.time() - t0) / 60), 'min')\n")

code("# 4. One test call\n"
     "body = {'model': P['name'], 'messages': [{'role': 'user', 'content': 'Reply with the JSON {\"ok\": true} and nothing else.'}], 'max_tokens': 2000}\n"
     "if P['kwargs']: body['chat_template_kwargs'] = P['kwargs']\n"
     "req = urllib.request.Request('http://localhost:8000/v1/chat/completions', json.dumps(body).encode(), {'Content-Type': 'application/json'})\n"
     "r = json.load(urllib.request.urlopen(req)); print(r['choices'][0]['message'].get('content'), r['usage'])\n")

code("# 5. Run everything (about 1 to 3 hours). Progress prints every 10 episodes; scores print at the end.\n"
     "env = dict(os.environ, OPEN_BASE_URL='http://localhost:8000/v1', OPEN_TEMPLATE_KWARGS=json.dumps(P['kwargs']),\n"
     "           OPEN_MAX_TOKENS=str(MAX_TOKENS), OPEN_USAGE_LOG=f\"{OR}/results/usage_{P['name']}.jsonl\")\n"
     "os.makedirs(OR + '/results', exist_ok=True)\n"
     "t0 = time.time()\n"
     "p = subprocess.Popen([sys.executable, 'run_open.py', P['name'], LANES, str(WORKERS)], cwd=OR, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)\n"
     "for line in p.stdout: print(line, end='')\n"
     "p.wait(); print('exit', p.returncode, 'after', round((time.time() - t0) / 60), 'min')\n")

code("# 6. Pack and download\n"
     "name = P['name']; z = f'{BASE}/OR_{name}'\n"
     "tmp = '/content/or_pack'; shutil.rmtree(tmp, ignore_errors=True)\n"
     "R = WORK + '/research'\n"
     "for d in [f'2026-12-12-second-model-package-001/runs/UCORE_{c}_{name}' for c in ('SHM1', 'SHTG', 'SHAN', 'SHVC')] + \\\n"
     "         [f'2026-12-16-{x}-001/runs/{name}' for x in ('fault-propagation', 'handoff-chain', 'world-drift')] + [f'2026-12-17-open-model-replication-001/results']:\n"
     "    if os.path.exists(f'{R}/{d}'): shutil.copytree(f'{R}/{d}', f'{tmp}/research/{d}')\n"
     "shutil.copy('/content/vllm.log', f'{tmp}/vllm_{name}.log')\n"
     "shutil.make_archive(z, 'zip', tmp)\n"
     "print(open(f'{OR}/results/{name}/scores.txt').read()[:6000] if os.path.exists(f'{OR}/results/{name}/scores.txt') else 'no scores yet')\n"
     "from google.colab import files\n"
     "files.download(z + '.zip')\n")

nb = {"cells": cells, "metadata": {"accelerator": "GPU", "colab": {"provenance": [], "gpuType": "A100", "machine_shape": "hm"},
      "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"}},
      "nbformat": 4, "nbformat_minor": 5}
(HERE / "OR_colab.ipynb").write_text(json.dumps(nb, indent=1))
print("written", (HERE / "OR_colab.ipynb").stat().st_size, "bytes;", kept, "files embedded from", commit)
