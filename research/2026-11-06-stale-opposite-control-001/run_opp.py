"""Run the opposite-error control. Usage: run_opp.py <model> [workers]"""

import importlib.util
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
STALE = HERE.parent / "2026-11-06-stale-userturn-001"
sys.path.insert(0, str(STALE))
spec = importlib.util.spec_from_file_location("run_stale", STALE / "run_stale.py")
rs = importlib.util.module_from_spec(spec)
sys.modules["run_stale"] = rs
spec.loader.exec_module(rs)
rh = rs.rh


def main():
    model = sys.argv[1]
    workers = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    out = HERE / "runs" / model
    out.mkdir(parents=True, exist_ok=True)
    cases = json.load(open(HERE / "CASES_OPP.json"))
    module = rh.r.native_module([])
    with ThreadPoolExecutor(workers) as pool:
        list(
            pool.map(lambda c: rh.one(model, out, c["index"], c["case"], module), cases)
        )
    print("finished", model, len(list(out.glob("*.json"))), flush=True)


if __name__ == "__main__":
    main()
