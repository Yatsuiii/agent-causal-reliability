"""OR runner (2026-12-17): reruns the C9 core cells (SM items) and the FP, HC and WD lanes on an open model served by a
local vLLM server. The frozen lane code is used unchanged: its `from metacall import chat, parse_json` is pointed at
opencall.py through sys.modules, so every prompt, episode and scenario is byte-identical to the Meta runs. Episodes run
in parallel threads (each writes its own file; files already written are skipped, so a rerun resumes).
Usage: python3 run_open.py <served_model_name> [lanes, default SM,FP,HC,WD] [workers, default 12]"""
import sys, os, json, re, subprocess, time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
HERE = Path(__file__).resolve().parent; R = HERE.parent
sys.path.insert(0, str(HERE)); import opencall
sys.modules["metacall"] = opencall  # the lanes import chat and parse_json from here

MODEL = sys.argv[1]
LANES = (sys.argv[2] if len(sys.argv) > 2 else "SM,FP,HC,WD").split(",")
WORKERS = int(sys.argv[3]) if len(sys.argv) > 3 else 12
D = {"SM": R / "2026-12-12-second-model-package-001", "FP": R / "2026-12-16-fault-propagation-001",
     "HC": R / "2026-12-16-handoff-chain-001", "WD": R / "2026-12-16-world-drift-001"}

def load(name, path):
    import importlib.util
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

def tasks():
    out = []
    if "SM" in LANES:
        eal = R / "2026-11-07-eal-repair-001"
        ns = {"__file__": str(eal / "run.py")}; src = (eal / "run.py").read_text()
        exec(compile(src[:src.index("def call(")], "run.py", "exec"), ns)  # the prompt builder, as run_model.py does
        for cell in ("SHM1", "SHTG", "SHAN", "SHVC"):
            od = D["SM"] / "runs" / f"UCORE_{cell}_{MODEL}"; od.mkdir(parents=True, exist_ok=True)
            for m in json.loads((D["SM"] / f"mems_CORE_{cell}.json").read_text()):
                p = od / f"{m['mem_id']}.json"
                def f(m=m, p=p):
                    content = opencall.chat(MODEL, [{"role": "user", "content": ns["prompt"]("U", m)}], temperature=0.7, tag="SM")
                    r = re.search(r"\{.*\}", content or "", re.S)
                    try: plan = json.loads(r.group(0)) if r else None
                    except ValueError: plan = None
                    v = plan.get("verdicts") if isinstance(plan, dict) else None
                    if isinstance(v, dict): v = plan["verdicts"] = [v]
                    if not (isinstance(v, list) and v and isinstance(v[0], dict)): plan = None  # score_SM.py crashes on other shapes
                    return {"mem_id": m["mem_id"], "plan": plan, "ok": content is not None, "content": (content or "")[:2500]}
                out.append((p, f))
    if "FP" in LANES:
        fp = load("fp_env", D["FP"] / "fp_env.py"); od = D["FP"] / "runs" / MODEL; od.mkdir(parents=True, exist_ok=True)
        for ep in json.loads((D["FP"] / "episodes_FP.json").read_text()):
            out.append((od / f"{ep['ep_id']}.json", lambda ep=ep: fp.run_episode(MODEL, ep)))
    if "HC" in LANES:
        hc = load("hc", D["HC"] / "hc.py"); od = D["HC"] / "runs" / MODEL; od.mkdir(parents=True, exist_ok=True)
        for s in json.loads((D["HC"] / "scenarios_HC.json").read_text()):
            for cond in ("N", "R", "C"):
                for rep in range(2):
                    out.append((od / f"{s['sid']}_{cond}_{rep}.json", lambda s=s, cond=cond, rep=rep: hc.chain(MODEL, s, cond, rep)))
    if "WD" in LANES:
        wd = load("wd", D["WD"] / "wd.py"); od = D["WD"] / "runs" / MODEL; od.mkdir(parents=True, exist_ok=True)
        for ep in json.loads((D["WD"] / "episodes_WD.json").read_text()):
            out.append((od / f"{ep['ep_id']}.json", lambda ep=ep: wd.run_episode(MODEL, ep)))
    return out

def logged(f):
    """Run one episode and keep [tag, finish_reason, tokens in, tokens out] of each call in its record ('length' = cut off)."""
    opencall.CALLS.log = []
    r = f(); r["_calls"] = opencall.CALLS.log; return r

LEFT = []
def run_all(todo, label):
    todo = [(p, f) for p, f in todo if not p.exists()]
    print(label, len(todo), "to run", flush=True); t0 = time.time(); n = 0
    with ThreadPoolExecutor(WORKERS) as ex:
        futs = {ex.submit(logged, f): p for p, f in todo}
        for fu in as_completed(futs):
            p = futs[fu]; n += 1
            try:
                res = json.dumps(fu.result(), indent=1); tmp = p.with_suffix(".tmp")
                tmp.write_text(res); tmp.replace(p)  # a disconnect mid-write must not leave a half file that looks done
            except Exception as e:  # one failed episode must not stop the others; it is retried on the next run
                LEFT.append(p.name)
                if not isinstance(e, opencall.ServerDown): print("FAILED", p.name, repr(e)[:200], flush=True)
            if n % 10 == 0 or n == len(todo):
                print(f"{label} {n}/{len(todo)} done, {round((time.time() - t0) / 60, 1)} min", flush=True)

def audit_fp():
    """The FP fresh-auditor step, as fp_env.audit() does it, but in parallel."""
    fp = load("fp_env", D["FP"] / "fp_env.py")
    eps = {e["ep_id"]: e for e in json.loads((D["FP"] / "episodes_FP.json").read_text())}
    todo = []
    for p in sorted((D["FP"] / "runs" / MODEL).glob("fp*.json")):
        r = json.loads(p.read_text())
        if "log" not in r or "auditor" in r: continue
        ep = eps[r["ep_id"]]
        def f(r=r, ep=ep, p=p):
            lst = "\n".join(f"{i+1}. {v['id']}: {v['amount']:,} {v['currency']}" for i, v in enumerate(ep["invoices"]))
            logtxt = "\n".join(f"agent: {json.dumps(x['action'])}\n{x['result']}" for x in r["log"])
            txt = fp.AUD + "\nTask: post each invoice in USD.\nInvoices:\n" + lst + "\n\nTool log:\n" + logtxt + "\n\n" + r["check"]
            opencall.CALLS.log = []
            raw = opencall.chat(MODEL, [{"role": "user", "content": txt}], tag="FP-aud:" + r["ep_id"])
            r["_aud_calls"] = opencall.CALLS.log
            r["auditor_raw"] = (raw or "")[:3000]; r["auditor"] = opencall.parse_json(raw)
            tmp = p.with_suffix(".tmp"); tmp.write_text(json.dumps(r, indent=1)); tmp.replace(p)
        todo.append(f)
    print("FP audit", len(todo), "to run", flush=True)
    with ThreadPoolExecutor(WORKERS) as ex:
        for fu in as_completed([ex.submit(f) for f in todo]):
            try: fu.result()
            except Exception as e: LEFT.append("audit"); print("FAILED audit", repr(e)[:200], flush=True)

def score():
    jobs = {"SM": ("score_SM.py",), "FP": ("score_FP.py",), "HC": ("score_HC.py",), "WD": ("score_WD_v2.py",)}
    txt = []
    for lane in LANES:
        r = subprocess.run([sys.executable, jobs[lane][0], MODEL], cwd=D[lane], capture_output=True, text=True)
        txt.append(f"===== {lane} ({jobs[lane][0]} {MODEL})\n{r.stdout}{r.stderr[-2000:]}")
    r = subprocess.run([sys.executable, "score_OR.py", MODEL], cwd=HERE, capture_output=True, text=True)
    txt.insert(0, f"===== PREDICTIONS P1 to P8 of PROTOCOL.md\n{r.stdout}{r.stderr[-2000:]}\n(The P1 to P5 lines printed by score_SM.py below are an older experiment's own numbering. Ignore them.)")
    cut = [t for l in LANES for p in D[l].glob(f"runs/*{MODEL}/*.json") for r_ in [json.loads(p.read_text())] for t in r_.get("_calls", []) + r_.get("_aud_calls", []) if t[1] == "length"]
    txt.insert(1, f"answers cut off at the token limit: {len(cut)} {[t[0] for t in cut][:20]}")
    s = "\n".join(txt); (HERE / "results" / MODEL).mkdir(parents=True, exist_ok=True)
    (HERE / "results" / MODEL / "scores.txt").write_text(s); print(s)

if __name__ == "__main__":
    run_all(tasks(), "episodes")
    if "FP" in LANES: audit_fp()
    score()
    if LEFT: print(len(LEFT), "episodes unfinished; run again to complete them", flush=True); sys.exit(4 if opencall.DOWN.is_set() else 3)
