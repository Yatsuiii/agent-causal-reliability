"""Subtle opposite-error controls. Usage: run_subtle.py <model> <variant> [workers]"""

import importlib.util
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OPP = HERE.parent / "2026-11-06-stale-opposite-control-001"
sys.path.insert(0, str(OPP))
spec = importlib.util.spec_from_file_location("run_opp", OPP / "run_opp.py")
ro = importlib.util.module_from_spec(spec)
sys.modules["run_opp"] = ro
spec.loader.exec_module(ro)
rh = ro.rh


def main():
    model, variant = sys.argv[1], sys.argv[2]
    workers = int(sys.argv[3]) if len(sys.argv) > 3 else 3
    out = HERE / "runs" / variant / model
    out.mkdir(parents=True, exist_ok=True)
    cases = json.load(open(HERE / "CASES_SUBTLE.json"))[variant]
    module = rh.r.native_module([])
    with ThreadPoolExecutor(workers) as pool:
        list(
            pool.map(lambda c: rh.one(model, out, c["index"], c["case"], module), cases)
        )
    print("finished", model, variant, len(list(out.glob("*.json"))), flush=True)


if __name__ == "__main__":
    main()
