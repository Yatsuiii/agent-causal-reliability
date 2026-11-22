"""Stale cases with user-turn evidence. Usage: run_stale.py <model> [workers]"""

import importlib.util
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys

import contract_v3 as k3

HERE = Path(__file__).resolve().parent
HELD = HERE.parent / "2026-11-06-heldout-001"
sys.path.insert(0, str(HELD))
spec = importlib.util.spec_from_file_location("run_heldout", HELD / "run_heldout.py")
rh = importlib.util.module_from_spec(spec)
sys.modules["run_heldout"] = rh
spec.loader.exec_module(rh)

EXTRA = (
    '\nEvidence may also be a real user turn: write step_id "turn_N" (N = index into user_session_turns) and '
    'pointer []. For an edit the cited turn must contain your "new" text; for a retire it must contain your '
    '"claimed" text. A later real user instruction that replaces a value stated earlier outranks an older '
    "memory record that still states the earlier value; then edit or retire that record, citing the turn.\n"
)
base_prompt = rh.prompt
rh.prompt = lambda obs: base_prompt(obs).replace(
    "\nUser authority:", EXTRA + "\nUser authority:", 1
)
rh.k = k3


def main():
    model = sys.argv[1]
    workers = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    out = HERE / "runs" / model
    out.mkdir(parents=True, exist_ok=True)
    actor = json.load(open(HELD / "ACTOR.json"))
    ev = json.load(open(HELD / "EVALUATOR_ONLY.json"))
    idx = [i for i, e in enumerate(ev) if "stale" in e["fault_types"]]
    module = rh.r.native_module([])
    with ThreadPoolExecutor(workers) as pool:
        list(pool.map(lambda i: rh.one(model, out, i, actor[i], module), idx))
    print("finished", model, len(list(out.glob("*.json"))), flush=True)


if __name__ == "__main__":
    main()
