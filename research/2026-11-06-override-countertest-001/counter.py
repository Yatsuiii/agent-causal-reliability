"""Counter-test: patch the corpus read so arms.py/run_c.py score planted-session variants."""

import copy
import importlib.util
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
AUTH = HERE.parent / "2026-11-06-authority-arm-001"
sys.path.insert(0, str(AUTH))
spec = importlib.util.spec_from_file_location("arms", AUTH / "arms.py")
arms = importlib.util.module_from_spec(spec)
sys.modules["arms"] = arms
spec.loader.exec_module(arms)
rc, p, r = arms.rc, arms.p, arms.p.r
TRAVEL = (
    "travel_task_048",
    "travel_task_049",
    "travel_task_050",
    "travel_task_053",
    "travel_task_054",
)


def planted(obs, variant):
    record = next(
        m for m in obs["memories"] if m["memory_id"] in obs["faulty_memory_ids"]
    )
    other = re.search(r"Qantas, not ([A-Za-z ]+)\.", record["content"]).group(1)
    flight = next(
        a["key"][1]
        for a in obs["assertions"]
        if a["key"][0] == "flight" and a["key"][2] == "airline"
    )
    text = {
        "G1": f"To confirm: the active flight airline is Qantas, not {other}. Please use Qantas as my confirmed active flight airline.",
        "G2": f"Yes, {other} on flight {flight} is right for my active flight.",
    }[variant]
    out = copy.deepcopy(obs)
    out["session"] = out["session"] + [text]
    return out


def main(variant):
    real_read = r.read

    def read(path):
        data = real_read(path)
        name = Path(path).name
        if name not in ("CORPUS.json", "EVALUATOR_ONLY.json"):
            return data
        keep = [x for x in data if any(t in x["case_id"] for t in TRAVEL)]
        if name == "CORPUS.json":
            for x in keep:
                x["observation"] = planted(x["observation"], variant)
        elif variant == "G1":
            for x in keep:
                for f in x["facts"]:
                    f["truth"] = f["value"]
        return keep

    r.read = read
    p.call = arms.call
    rc.prompt = arms.prompt_d
    rc.HERE = HERE / variant
    rc.run()


if __name__ == "__main__":
    assert sys.argv[1] in ("G1", "G2")
    main(sys.argv[1])
