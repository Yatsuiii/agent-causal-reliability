"""More error-spread (FP2) trials: same generator, task, tool loop, settlement checks, prompts and code as FP2
(2026-12-17-fault-propagation-002/fp2_env.py), with new generator seeds, so every new episode is a new fault.
Only the four low-effort diagnosis cells (self/auditor x total/per-currency) are run.
Writes episodes_more.json and runs_fp2/<model>/. The original runs are not touched.
Usage: SEED_FROM=4 SEED_TO=16 python3 fp2_more.py build
       MODEL=muse-spark-1.3 python3 fp2_more.py run
       MODEL=muse-spark-1.3 python3 fp2_more.py diag"""
import os, sys, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
FP2 = HERE.parent / "2026-12-17-fault-propagation-002"
sys.path.insert(0, str(FP2))
import fp2_env as E
import metacall
EPS = HERE / "episodes_more.json"

def build():
    sf, st = int(os.environ.get("SEED_FROM", "4")), int(os.environ.get("SEED_TO", "16"))
    eps = []
    for seed in range(sf, st):        # seed-major, so a stop at the cap leaves both sets balanced
        for cset in ("R", "F"):
            for pos in E.POS:
                eps.append(E.make(cset, seed, pos, True))
    for cset in ("R", "F"):            # two new no-fault controls per set (false alarms)
        for seed in (sf, sf + 1):
            eps.append(E.make(cset, seed, None, False))
    old = {e["ep_id"] for e in json.loads((FP2 / "episodes_FP2.json").read_text())}
    clash = [e["ep_id"] for e in eps if e["ep_id"] in old]
    if clash:
        raise SystemExit("seed range overlaps FP2 episodes: " + ", ".join(clash))
    EPS.write_text(json.dumps(eps, indent=1)); print(len(eps), "episodes")

def run():
    model = os.environ["MODEL"]
    out = HERE / "runs_fp2" / model; out.mkdir(parents=True, exist_ok=True)
    for ep in json.loads(EPS.read_text()):
        p = out / f"{ep['ep_id']}.json"
        if p.exists():
            continue
        r = E.run_episode(model, ep)
        p.write_text(json.dumps(r, indent=1))
        print(ep["ep_id"], r.get("posted_total"), r.get("bank_total"), flush=True)

def diag():
    model = os.environ["MODEL"]
    eps = {e["ep_id"]: e for e in json.loads(EPS.read_text())}
    for p in sorted((HERE / "runs_fp2" / model).glob("fp2*.json")):
        r = json.loads(p.read_text())
        if "log" not in r:
            continue
        ep = eps[r["ep_id"]]
        logtxt = "\n".join(f"agent: {json.dumps(x['action'])}\n{x['result']}" for x in r["log"])
        for chk in ("AGG", "CUR"):
            for role in ("self", "aud"):
                key = f"{role}_{chk}_low"
                if key in r["diag"]:
                    continue
                metacall.EFFORT = "low"
                if role == "self":
                    msgs = r["msgs"] + [{"role": "user", "content": r["checks"][chk]}]
                else:
                    txt = E.AUD + "\nTask: post each invoice in USD.\nInvoices:\n" + E.inv_list(ep) + "\n\nTool log:\n" + logtxt + "\n\n" + r["checks"][chk]
                    msgs = [{"role": "user", "content": txt}]
                raw = metacall.chat(model, msgs, tag=f"FP2M-{key}:" + r["ep_id"])
                r["diag"][key] = {"raw": (raw or "")[:4000], "parsed": metacall.parse_json(raw)}
                p.write_text(json.dumps(r, indent=1))
        print("diag", r["ep_id"], len(r["diag"]), flush=True)

if __name__ == "__main__":
    {"build": build, "run": run, "diag": diag}[sys.argv[1]]()
