"""Build the held-out case inputs mechanically (no typed assertions) and split actor/evaluator data."""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path("/run/media/Yatsuiii/Windows-SSD/Users/lenovo/agent-causal-reliability")
SOURCE = ROOT / "external/reading-010-memory-rollback/data/controlled_benchmark"
PRIOR = ROOT / "data/derived/reading-010/run-001"
EXPOSED = Path.home() / ".plans/research-preservation/exposed_task_ids.json"
DROP = {
    "fault_type",
    "oracle_refs",
    "fact_key",
    "fact_value",
    "entity_id",
    "valid_from",
    "valid_to",
    "oracle_role",
}


def rows(path, task):
    return [
        x
        for line in Path(path).read_text().splitlines()
        if line.strip() and (x := json.loads(line)).get("task_id") == task
    ]


def main():
    exposed = set(json.load(open(EXPOSED)))
    registry = [
        json.loads(line)
        for line in (SOURCE / "registry.jsonl").read_text().splitlines()
    ]
    actor, evaluator = [], []
    for i, case in enumerate(registry):
        task = case["task_id"]
        if task in exposed:
            continue
        stages = json.load(open(PRIOR / f"cases/case-{i + 1:03d}/STAGES.json"))
        assert stages["affected"]["task_id"] == task, (i, task)
        paths = {k: SOURCE / v for k, v in case["paths"].items()}
        domain = case["domain"]
        truth = next(
            x
            for x in map(
                json.loads,
                (SOURCE / domain / "ground_truth.jsonl").read_text().splitlines(),
            )
            if x["task_id"] == task
        )
        obs = {
            "session": rows(paths["session"], task)[0]["session"],
            "memories": [
                {k: v for k, v in m.items() if k not in DROP}
                for m in rows(paths["faulty_memories"], task)
            ],
            "steps": [
                {k: v for k, v in s.items() if k not in DROP}
                for s in rows(paths["faulty_tracesteps"], task)
            ],
            "faulty_memory_ids": case["faulty_memory_ids"],
            "affected_node_ids": stages["affected"]["affected_node_ids"],
            "assertions": [],
        }
        actor.append({"case_id": case["case_id"], "observation": obs})
        evaluator.append(
            {
                "case_id": case["case_id"],
                "task_id": task,
                "fault_types": truth["fault_types"],
                "memory_ground_truth": truth["memory_ground_truth"],
                "expected_output": truth["expected_output"],
            }
        )
    (HERE / "ACTOR.json").write_text(json.dumps(actor))
    (HERE / "EVALUATOR_ONLY.json").write_text(json.dumps(evaluator))
    (HERE / "EXPOSED_EXCLUDED.json").write_text(json.dumps(sorted(exposed)))
    print(len(actor), "held-out cases")


if __name__ == "__main__":
    main()
