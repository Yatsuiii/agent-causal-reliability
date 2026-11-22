"""Run one (arm, model, temperature, run index). Usage: run_arm.py <arm> <model> <temp> <run> [workers]"""

import importlib.util
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys
import time
import urllib.request

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
STALE = BASE / "2026-11-06-stale-userturn-001"
HELD = BASE / "2026-11-06-heldout-001"
sys.path.insert(0, str(STALE))
spec = importlib.util.spec_from_file_location("run_stale", STALE / "run_stale.py")
rs = importlib.util.module_from_spec(spec)
sys.modules["run_stale"] = rs
spec.loader.exec_module(rs)
rh = rs.rh


def make_call(temp):
    def call(model, text):
        payload = json.dumps(
            {
                "model": "accounts/fireworks/models/" + model,
                "messages": [{"role": "user", "content": text}],
                "temperature": temp,
                "max_tokens": 16000,
            }
        ).encode()
        req = urllib.request.Request(
            rh.URL,
            payload,
            {
                "Authorization": "Bearer " + rh.KEY.read_text().strip(),
                "Content-Type": "application/json",
            },
        )
        for attempt in range(4):
            try:
                return json.load(urllib.request.urlopen(req, timeout=600))
            except Exception:
                time.sleep(20 * (attempt + 1))
        raise RuntimeError("call failed")

    return call


def cases_for(arm):
    if arm == "stale":
        actor = json.load(open(HELD / "ACTOR.json"))
        ev = json.load(open(HELD / "EVALUATOR_ONLY.json"))
        return [(i, actor[i]) for i, e in enumerate(ev) if "stale" in e["fault_types"]]
    if arm == "opp_explicit":
        rows = json.load(
            open(BASE / "2026-11-06-stale-opposite-control-001" / "CASES_OPP.json")
        )
    else:
        rows = json.load(
            open(BASE / "2026-11-06-stale-subtle-control-001" / "CASES_SUBTLE.json")
        )[arm.split("_", 1)[1]]
    return [(c["index"], c["case"]) for c in rows]


def main():
    arm, model, temp, run = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]
    workers = int(sys.argv[5]) if len(sys.argv) > 5 else 3
    out = HERE / "runs" / arm / f"{model}_t{temp}_r{run}"
    out.mkdir(parents=True, exist_ok=True)
    rh.call = make_call(temp)
    module = rh.r.native_module([])
    with ThreadPoolExecutor(workers) as pool:
        list(
            pool.map(
                lambda ic: rh.one(model, out, ic[0], ic[1], module), cases_for(arm)
            )
        )
    print("finished", arm, model, temp, run, len(list(out.glob("*.json"))), flush=True)


if __name__ == "__main__":
    main()
