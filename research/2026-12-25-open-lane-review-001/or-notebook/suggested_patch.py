"""Writes corrected copies of the OR notebook files to a new directory; edits nothing in place.
Usage: python3 suggested_patch.py <2026-12-17-open-model-replication-001 dir> <new dir>
Writes opencall.py, run_open.py, score_OR.py, PROTOCOL.md, build_notebook_open.py and a ready OR_colab.ipynb."""
import sys, re, io, json, gzip, base64, tarfile
from pathlib import Path
SRC, DST = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
if DST.exists(): raise SystemExit("the output directory must be new")
def sub(t, pairs):
    for a, b in pairs:
        assert t.count(a) == 1, (t.count(a), a[:90])
        t = t.replace(a, b)
    return t

oc = sub((SRC / "opencall.py").read_text(), [
('parse_json = _frozen.parse_json  # unchanged\n', '''
def _num(v):
    try: return float(str(v).replace(",", "").replace("$", ""))
    except ValueError: return None

def parse_json(text):
    """The frozen parser, then a shape check: the frozen lane code and scorers crash on a non-object args, corrections or a
    non-list wrong_invoices, and one such reply would lose the episode or the whole lane's scores."""
    a = _frozen.parse_json(text)
    if not isinstance(a, dict): return None
    g = a.get("args")
    if g is not None and not isinstance(g, dict):
        a["args_raw"] = g; a["args"] = {"memory_note": g} if a.get("action") == "finish" and isinstance(g, str) else {}
    if "corrections" in a:
        c = a["corrections"] if isinstance(a["corrections"], dict) else {}
        a["corrections"] = {k: _num(v) for k, v in c.items() if _num(v) is not None}
    if "wrong_invoices" in a and not isinstance(a["wrong_invoices"], list):
        a["wrong_invoices"] = [a["wrong_invoices"]] if isinstance(a["wrong_invoices"], str) else []
    if isinstance(a.get("anything_wrong"), str): a["anything_wrong"] = a["anything_wrong"].strip().lower() == "true"
    return a

class ServerDown(RuntimeError): pass
DOWN = threading.Event()   # set once the server is gone, so the queued episodes stop at once
STUCK = []
CALLS = threading.local()  # finish reason and tokens of every call of the current episode

def alive():
    try: urllib.request.urlopen(BASE + "/models", timeout=20); return True
    except Exception: return False
'''),
('"12000"))\n', '"24000"))\nSAMPLING = json.loads(os.environ.get("OPEN_SAMPLING", "{}"))  # the model card\'s values; replaces the lanes\' 0.7\n'),
('"max_tokens": MAXTOK}\n', '"max_tokens": MAXTOK, **SAMPLING}\n'),
('    for a in range(5):\n', '    for a in range(5):\n        if DOWN.is_set(): raise ServerDown("the model server is down")\n'),
('timeout=1800', 'timeout=2400'),
('            u = reply.get("usage") or {}\n', '            STUCK.clear(); u = reply.get("usage") or {}\n'),
('        except Exception:\n            time.sleep(10 * (a + 1))\n    # Outage', '''        except Exception as e:
            if isinstance(e, TimeoutError) or isinstance(getattr(e, "reason", None), TimeoutError):
                STUCK.append(tag)  # no answer in 40 minutes: do not wait 5 times; after 3 in a row the server counts as down
                if len(STUCK) >= 3: DOWN.set()
                raise RuntimeError("timeout")
            time.sleep(10 * (a + 1))
    # Outage'''),
('            if USAGE:\n', '''            fin = (reply.get("choices") or [{}])[0].get("finish_reason")
            if getattr(CALLS, "log", None) is not None:
                CALLS.log.append([tag, fin, u.get("prompt_tokens"), u.get("completion_tokens")])
            if USAGE:
'''),
('"tag": tag})', '"tag": tag, "finish": fin})'),
('                return None\n', '                raise RuntimeError("HTTP 400")  # no file is written; None here was saved as a finished record\n'),
('    raise RuntimeError("no answer from the model server after 5 tries")', '''    if not alive():
        DOWN.set(); raise ServerDown("the model server is down")
    raise RuntimeError("no answer from the model server after 5 tries")'''),
])
ro = sub((SRC / "run_open.py").read_text(), [
('                    except ValueError: plan = None\n', '''                    except ValueError: plan = None
                    v = plan.get("verdicts") if isinstance(plan, dict) else None
                    if isinstance(v, dict): v = plan["verdicts"] = [v]
                    if not (isinstance(v, list) and v and isinstance(v[0], dict)): plan = None  # score_SM.py crashes on other shapes
'''),
('def run_all(todo, label):\n', '''def logged(f):
    """Run one episode and keep [tag, finish_reason, tokens in, tokens out] of each call in its record ('length' = cut off)."""
    opencall.CALLS.log = []
    r = f(); r["_calls"] = opencall.CALLS.log; return r

LEFT = []
def run_all(todo, label):
'''),
('futs = {ex.submit(f): p for p, f in todo}', 'futs = {ex.submit(logged, f): p for p, f in todo}'),
('                print("FAILED", p.name, repr(e)[:200], flush=True)', '                LEFT.append(p.name)\n                if not isinstance(e, opencall.ServerDown): print("FAILED", p.name, repr(e)[:200], flush=True)'),
('            raw = opencall.chat(MODEL, [{"role": "user", "content": txt}], tag="FP-aud:" + r["ep_id"])\n', '            opencall.CALLS.log = []\n            raw = opencall.chat(MODEL, [{"role": "user", "content": txt}], tag="FP-aud:" + r["ep_id"])\n            r["_aud_calls"] = opencall.CALLS.log\n'),
('except Exception as e: print("FAILED audit", repr(e)[:200], flush=True)', 'except Exception as e: LEFT.append("audit"); print("FAILED audit", repr(e)[:200], flush=True)'),
('    s = "\\n".join(txt);', '''    r = subprocess.run([sys.executable, "score_OR.py", MODEL], cwd=HERE, capture_output=True, text=True)
    txt.insert(0, f"===== PREDICTIONS P1 to P8 of PROTOCOL.md\\n{r.stdout}{r.stderr[-2000:]}\\n(The P1 to P5 lines printed by score_SM.py below are an older experiment's own numbering. Ignore them.)")
    cut = [t for l in LANES for p in D[l].glob(f"runs/*{MODEL}/*.json") for r_ in [json.loads(p.read_text())] for t in r_.get("_calls", []) + r_.get("_aud_calls", []) if t[1] == "length"]
    txt.insert(1, f"answers cut off at the token limit: {len(cut)} {[t[0] for t in cut][:20]}")
    s = "\\n".join(txt);'''),
('    score()\n', '    score()\n    if LEFT: print(len(LEFT), "episodes unfinished; run again to complete them", flush=True); sys.exit(4 if opencall.DOWN.is_set() else 3)\n'),
])
so = (Path(__file__).resolve().parent / "score_OR.py").read_text()
pr = sub((SRC / "PROTOCOL.md").read_text(), [
('Both temperature 0.7 as in the Meta runs, max 12000 new tokens, one run.',
 'Sampling follows each model card (changed 2026-12-25, before any run): Qwen temperature 1.0, top_p 0.95, top_k 20, with preserve_thinking off because the lanes do not return past reasoning; Gemma temperature 1.0, top_p 0.95, top_k 64. The Meta runs used 0.7, so sampling differs from them. Max 24000 new tokens (4 of the 12 subtle Ember self-diagnoses used more than 12000), one run. vLLM 0.35.0, model revisions pinned in the notebook.\nScoring (added 2026-12-25, before any run): score_OR.py applies P1 to P8; missing files or more than 10 percent unparsed give NOT SCORED; replies with a malformed args, corrections or verdicts field are repaired or counted unparsed as coded in opencall.py and run_open.py. For P8 the count that also treats invented values as wrong is reported beside the preregistered one; the refused lookup in arm X is kept, for identity with the Meta runs, and counted.'),
('max 12000', 'max 24000')][:1])

CELLS = {}
CELLS["0"] = '''# 0. Settings
MODEL = 'Qwen/Qwen3.8-27B'          # run 1. Run 2: 'google/gemma-4-31B-it'
LANES = 'SM,FP,HC,WD'               # SM = the C9 core cells
WORKERS = 12                        # parallel episodes
MAX_MODEL_LEN = 49152
MAX_TOKENS = 24000
VLLM = 'vllm==0.35.0'
RELEASE_GPU = True                  # give the GPU back at the end, so it stops using units
PRESETS = {
    'Qwen/Qwen3.8-27B': dict(name='qwen3.8-27b', rev='37561816e66b5b9153b1b64c10968c18c1e6f4a0',
        kwargs={'reasoning_effort': 'low', 'preserve_thinking': False}, sampling={'temperature': 1.0, 'top_p': 0.95, 'top_k': 20}, args=['--reasoning-parser', 'qwen3']),
    'google/gemma-4-31B-it': dict(name='gemma-4-31b-it', rev='842da3794eaa0b77d5f08bae87a17459d91ff475',
        kwargs={'enable_thinking': False}, sampling={'temperature': 1.0, 'top_p': 0.95, 'top_k': 64}, args=['--reasoning-parser', 'gemma4']),  # thinking off (its default)
}
P = PRESETS[MODEL]
'''
CELLS["1a"] = '''# 1. GPU, Drive, files
import os, sys, json, time, subprocess, gzip, base64, tarfile, io, shutil
q = subprocess.run(['nvidia-smi', '--query-gpu=name,memory.total,driver_version', '--format=csv,noheader,nounits'], capture_output=True, text=True).stdout.strip()
print(q or 'no GPU')
gpu = q.splitlines()[0].split(', ') if q else ['none', '0', '0']
if int(gpu[1]) < 78000: raise SystemExit('STOP: this GPU is too small (needs 80 GB). Runtime > Change runtime type: A100 80 GB (try High-RAM on), or G4. Then Run all.')
if int(gpu[2].split('.')[0]) < 580: raise SystemExit('STOP: the GPU driver is older than 580, which vLLM 0.35 (CUDA 13) needs. Send this line to the project thread.')
if shutil.disk_usage('/content').free < 95e9: raise SystemExit('STOP: less than 95 GB of disk free')
from google.colab import drive
drive.mount('/content/drive')
'''
CELLS["1b"] = '''os.makedirs(WORK, exist_ok=True)   # code is always refreshed; finished episodes under runs/ are not in the archive and are kept
tarfile.open(fileobj=io.BytesIO(gzip.decompress(base64.b64decode(BLOB)))).extractall(WORK, filter='data')
OR = WORK + '/research/2026-12-17-open-model-replication-001'
os.makedirs(OR + '/results', exist_ok=True)
stamp = json.dumps([MODEL, P['rev'], P['kwargs'], P['sampling'], MAX_TOKENS, VLLM]); sp = f"{OR}/results/settings_{P['name']}.json"
if os.path.exists(sp) and open(sp).read() != stamp: raise SystemExit('STOP: earlier episodes were made with other settings: ' + open(sp).read())
open(sp, 'w').write(stamp)
print('working in', WORK)
'''
CELLS["2"] = '''# 2. Install vLLM in its own environment (about 5 minutes) and download the model (55 to 63 GB)
V = '/content/venv'; ENV = {k: v for k, v in os.environ.items() if k not in ('PYTHONPATH', 'MPLBACKEND')}
ENV['PATH'] = V + '/bin:' + ENV['PATH']
if not os.path.exists(V + '/ok'):
    subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'uv'], check=True)
    subprocess.run([sys.executable, '-m', 'uv', 'venv', '--clear', '--python', sys.executable, V], check=True)
    subprocess.run([sys.executable, '-m', 'uv', 'pip', 'install', '-q', '--python', V + '/bin/python', VLLM], check=True)
    subprocess.run([V + '/bin/python', '-c', 'import torch, transformers; from importlib.metadata import version; assert torch.cuda.is_available(), "torch sees no GPU"; print(version("vllm"), torch.__version__, transformers.__version__)'], check=True, env=ENV)
    open(V + '/ok', 'w').close()
MDIR = '/content/model_' + P['name']
for a in range(8):   # Hugging Face may refuse shared Colab addresses for a while (HTTP 429); a retry continues where it stopped
    if subprocess.run([V + '/bin/hf', 'download', MODEL, '--revision', P['rev'], '--local-dir', MDIR], env=ENV, stdout=subprocess.DEVNULL).returncode == 0: break
    print('download interrupted, trying again', a + 1, flush=True); time.sleep(60)
else: raise SystemExit('STOP: the model did not download')
print('model ready,', round(sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(MDIR) for f in fs) / 1e9, 1), 'GB')
'''
CELLS["3"] = '''# 3. Start the model server (load and warm-up, about 5 to 15 minutes)
import urllib.request
def start_server():
    log = open('/content/vllm.log', 'a')
    cmd = [V + '/bin/vllm', 'serve', MDIR, '--served-model-name', P['name'], '--max-model-len', str(MAX_MODEL_LEN),
           '--gpu-memory-utilization', '0.92', '--port', '8000'] + P['args']
    s = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, env=ENV); t0 = time.time()
    while True:
        try:
            urllib.request.urlopen('http://localhost:8000/v1/models', timeout=5); break
        except Exception:
            if s.poll() is not None or time.time() - t0 > 2400:
                s.kill(); shutil.copy('/content/vllm.log', f"{OR}/results/vllm_failed_{P['name']}.log")
                print(open('/content/vllm.log').read()[-6000:]); raise SystemExit('STOP: the server did not start; see the log above')
            time.sleep(20); print('waiting for the server,', round((time.time() - t0) / 60), 'min', flush=True)
    print('server up after', round((time.time() - t0) / 60), 'min'); return s
if 'server' not in globals() or server.poll() is not None: server = start_server()
'''
CELLS["4"] = '''# 4. One test call
body = {'model': P['name'], 'messages': [{'role': 'user', 'content': 'Reply with the JSON {"ok": true} and nothing else.'}], 'max_tokens': 4000, 'chat_template_kwargs': P['kwargs'], **P['sampling']}
req = urllib.request.Request('http://localhost:8000/v1/chat/completions', json.dumps(body).encode(), {'Content-Type': 'application/json'})
try: r = json.load(urllib.request.urlopen(req, timeout=600))
except urllib.error.HTTPError as e: raise SystemExit('STOP: the test call failed: ' + e.read().decode()[:1000])
c = r['choices'][0]; print(c['finish_reason'], repr(c['message'].get('content')), r['usage'])
if '"ok"' not in (c['message'].get('content') or '') or 'think>' in c['message']['content']: raise SystemExit('STOP: the test answer is not clean')
'''
CELLS["5"] = '''# 5. Run everything (about 1 to 3 hours). Progress prints every 10 episodes; scores print at the end.
env = dict(os.environ, OPEN_BASE_URL='http://localhost:8000/v1', OPEN_TEMPLATE_KWARGS=json.dumps(P['kwargs']), OPEN_SAMPLING=json.dumps(P['sampling']),
           OPEN_MAX_TOKENS=str(MAX_TOKENS), OPEN_USAGE_LOG=f"{OR}/results/usage_{P['name']}.jsonl")
t0 = time.time()
for attempt in range(3):   # finished episodes are skipped, so another pass only fills holes
    if server.poll() is not None: print('the server stopped; starting it again'); server = start_server()
    p = subprocess.Popen([sys.executable, '-u', 'run_open.py', P['name'], LANES, str(WORKERS)], cwd=OR, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    for line in p.stdout: print(line, end='')
    p.wait(); print('exit', p.returncode, 'after', round((time.time() - t0) / 60), 'min')
    if p.returncode == 0: break
    if p.returncode == 4: server.kill(); server.wait()   # gone or stuck: the next pass starts a new one
'''
CELLS["6"] = '''# 6. Pack, download, release the GPU
name = P['name']; z = f'{BASE}/OR_{name}'
tmp = '/content/or_pack'; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
R = WORK + '/research'
for d in [f'2026-12-12-second-model-package-001/runs/UCORE_{c}_{name}' for c in ('SHM1', 'SHTG', 'SHAN', 'SHVC')] + \\
         [f'2026-12-16-{x}-001/runs/{name}' for x in ('fault-propagation', 'handoff-chain', 'world-drift')] + ['2026-12-17-open-model-replication-001/results']:
    if os.path.exists(f'{R}/{d}'): shutil.copytree(f'{R}/{d}', f'{tmp}/research/{d}')
if os.path.exists('/content/vllm.log'): shutil.copy('/content/vllm.log', f'{tmp}/vllm_{name}.log')
made = shutil.make_archive('/content/OR_' + name, 'zip', tmp); shutil.copy(made, z + '.zip')
print(open(f'{OR}/results/{name}/scores.txt').read()[:6000] if os.path.exists(f'{OR}/results/{name}/scores.txt') else 'no scores yet')
from google.colab import files, runtime
try: files.download(made)
except Exception as e: print('download did not start; the zip is in MyDrive/OR_runs', e)
if RELEASE_GPU:
    time.sleep(90); drive.flush_and_unmount(); runtime.unassign()
'''
blob_marker = "@@BLOB@@"
CELLS["1"] = CELLS["1a"] + "BASE = '/content/drive/MyDrive/OR_runs'\nWORK = BASE + '/acr'\nBLOB = '" + blob_marker + "'\n" + CELLS["1b"]

DST.mkdir(parents=True)
for n, t in (("opencall.py", oc), ("run_open.py", ro), ("score_OR.py", so), ("PROTOCOL.md", pr)): (DST / n).write_text(t)
(DST / "cells.json").write_text(json.dumps([CELLS[k] for k in "0123456"], indent=1))

# builder: the notebook cells come from cells.json, and this folder's own files from the working folder
b = (SRC / "build_notebook_open.py").read_text()
i = b.index("code(\"# 0. Settings"); j = b.index("nb = {")
b = b[:i] + 'for c in json.loads((HERE / "cells.json").read_text()): code(c.replace("@@BLOB@@", blob))\n\n' + b[j:]
b = sub(b, [('run_open.py",\n         "research/2026-12-17-open-model-replication-001/PROTOCOL.md"]', 'run_open.py",\n         "research/2026-12-17-open-model-replication-001/score_OR.py", "research/2026-12-17-open-model-replication-001/PROTOCOL.md"]')])
(DST / "build_notebook_open.py").write_text(b)

# ready notebook, without git: same embedded files as the current notebook, with the four changed ones swapped in
nb = json.loads((SRC / "OR_colab.ipynb").read_text())
old = re.search(r"BLOB = '([^']+)'", "".join(nb["cells"][2]["source"])).group(1)
src = tarfile.open(fileobj=io.BytesIO(gzip.decompress(base64.b64decode(old)))); buf = io.BytesIO(); dst = tarfile.open(fileobj=buf, mode="w")
pre = "research/2026-12-17-open-model-replication-001/"; new = {pre + n: (DST / n).read_bytes() for n in ("opencall.py", "run_open.py", "score_OR.py", "PROTOCOL.md")}
for m in src.getmembers():
    if m.name not in new: dst.addfile(m, src.extractfile(m) if m.isfile() else None)
for n, data in new.items():
    m = tarfile.TarInfo(n); m.size = len(data); m.mode = 0o644; dst.addfile(m, io.BytesIO(data))
dst.close(); blob = base64.b64encode(gzip.compress(buf.getvalue(), 9)).decode()
head = nb["cells"][0]; head["source"] = "".join(head["source"]).replace("GPU = **A100** (pick the 80 GB one if offered) or **G4**. High-RAM on.", "GPU = **A100, 80 GB** or **G4**, High-RAM on. The notebook stops at once if the GPU is too small.")
nb["cells"] = [head] + [{"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": CELLS[k].replace(blob_marker, blob)} for k in "0123456"]
(DST / "OR_colab.ipynb").write_text(json.dumps(nb, indent=1))
print("written to", DST)
