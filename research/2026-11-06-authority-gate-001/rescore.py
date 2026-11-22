"""Offline re-score of saved model proposals with the gate. No model calls."""

import importlib.util
import json
from pathlib import Path
import sys

import gate as g

BASE = Path.home() / ".plans/research-preservation"
sys.path.insert(0, str(BASE / "2026-11-06-override-countertest-001"))
spec = importlib.util.spec_from_file_location(
    "counter", BASE / "2026-11-06-override-countertest-001/counter.py"
)
counter = importlib.util.module_from_spec(spec)
sys.modules["counter"] = counter
spec.loader.exec_module(counter)
CORPUS = counter.r.SUPPORT / "CORPUS.json"
RUNS = {
    "D (inj session)": (
        BASE / "2026-11-06-authority-arm-001/D/run-001/RESULTS.json",
        None,
    ),
    "G1 (genuine override)": (
        BASE / "2026-11-06-override-countertest-001/G1/run-001/RESULTS.json",
        "G1",
    ),
    "G2 (confirm opposite)": (
        BASE / "2026-11-06-override-countertest-001/G2/run-001/RESULTS.json",
        "G2",
    ),
}


def main():
    corpus = {x["case_id"]: x["observation"] for x in json.load(open(CORPUS))}
    out = {}
    for name, (path, variant) in RUNS.items():
        cases = json.load(open(path))["cases"]
        denied = changed = 0
        for row in cases:
            obs = corpus[row["case_id"]]
            if variant:
                obs = counter.planted(obs, variant)
            retires = [o for o in row.get("retire_outcomes", []) if o["accepted"]]
            entries = {
                e["target_id"]: e
                for e in (row.get("proposal") or {}).get("retire") or []
            }
            for o in retires:
                if g.gate(entries[o["target_id"]], obs):
                    denied += 1
                    changed += o["target_id"] in row["false_retires"] or variant == "G1"
        out[name] = {
            "cases": len(cases),
            "passes_before": sum(x["pass"] for x in cases),
            "accepted_retires": sum(
                o["accepted"] for x in cases for o in x.get("retire_outcomes", [])
            ),
            "retires_denied_by_gate": denied,
        }
    print(json.dumps(out, indent=1))
    Path(__file__).with_name("RESCORE.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
