"""More handoff-chain trials: same scenarios, prompts, model settings and code as HC (2026-12-16-handoff-chain-001/hc.py),
only extra reps. Writes to runs_hc/<model>/. The original runs are not touched.
Usage: MODEL=muse-spark-1.3 REP_FROM=2 REP_TO=10 CONDS=R python3 hc_more.py"""
import os, sys, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
HC = HERE.parent / "2026-12-16-handoff-chain-001"
sys.path.insert(0, str(HC))
import hc

def main():
    model = os.environ["MODEL"]
    rf, rt = int(os.environ.get("REP_FROM", "2")), int(os.environ.get("REP_TO", "10"))
    conds = os.environ.get("CONDS", "R").split(",")
    out = HERE / "runs_hc" / model; out.mkdir(parents=True, exist_ok=True)
    scen = json.loads((HC / "scenarios_HC.json").read_text())
    for rep in range(rf, rt):          # rep-major, so a stop at the cap leaves whole reps
        for s in scen:
            for cond in conds:
                p = out / f"{s['sid']}_{cond}_{rep}.json"
                if p.exists():
                    continue
                p.write_text(json.dumps(hc.chain(model, s, cond, rep), indent=1)); print(p.name, flush=True)

if __name__ == "__main__":
    main()
