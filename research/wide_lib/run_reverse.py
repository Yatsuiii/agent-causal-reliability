"""Run an experiment's items in reverse order as a second worker (does not change any frozen file; items already written are skipped).
Usage: MODEL=... python3 run_reverse.py <exp_dir> <module>"""
import sys, os, json, importlib
from pathlib import Path
d = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(d)); os.chdir(d)
m = importlib.import_module(sys.argv[2]); model = os.environ["MODEL"]
out = d / "runs" / model; out.mkdir(parents=True, exist_ok=True)
claim = lambda p: (p.exists() or (p.with_suffix(".lock")).exists()) or (p.with_suffix(".lock").write_text("rev") and False)
if sys.argv[2] == "hc":
    for s in reversed(json.loads((d / "scenarios_HC.json").read_text())):
        for cond in ("C", "R", "N"):
            for rep in (1, 0):
                p = out / f"{s['sid']}_{cond}_{rep}.json"
                if p.exists(): continue
                r = m.chain(model, s, cond, rep)
                if not p.exists(): p.write_text(json.dumps(r, indent=1)); print(p.name, flush=True)
elif sys.argv[2] in ("fp_env", "wd"):
    f = "episodes_FP.json" if sys.argv[2] == "fp_env" else "episodes_WD.json"
    for ep in reversed(json.loads((d / f).read_text())):
        p = out / f"{ep['ep_id']}.json"
        if p.exists(): continue
        r = m.run_episode(model, ep)
        if not p.exists(): p.write_text(json.dumps(r, indent=1)); print(p.name, flush=True)
elif sys.argv[2] == "cm":
    for s in reversed(json.loads((d / "scenarios_CM.json").read_text())):
        for B in (250, 80):
            for rep in (1, 0):
                p = out / f"{s['sid']}_{B}_{rep}.json"
                if p.exists(): continue
                r = m.run_one(model, s, B, rep)
                if not p.exists(): p.write_text(json.dumps(r, indent=1)); print(p.name, flush=True)
