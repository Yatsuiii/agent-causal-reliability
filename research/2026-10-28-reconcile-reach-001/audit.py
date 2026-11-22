"""Read-only forty-prefix reach audit of an unchanged ordinary selector."""

import argparse
from collections import Counter, defaultdict
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
SELECTOR = BASE / "2026-10-28-source-reconcile-001"
sys.path.insert(0, str(BASE / "2026-10-27-cutoff-state-availability-001"))
import diagnose  # noqa: E402

spec = importlib.util.spec_from_file_location(
    "sealed_reconcile", SELECTOR / "reconcile.py"
)
selector = importlib.util.module_from_spec(spec)
spec.loader.exec_module(selector)
PROJECT = Path("/run/media/Yatsuiii/Windows-SSD/Users/lenovo/agent-causal-reliability")


def read(path):
    return json.loads(Path(path).read_bytes())


def inventory():
    root = BASE / "2026-10-27-controlled-prefix-audit-001/run-001/CASES.jsonl"
    closure = BASE / "2026-10-27-memory-input-contract-001/run-001/CASES.jsonl"
    rows = [json.loads(line) for line in root.read_text().splitlines()]
    closed = {
        r["case_id"]
        for r in map(json.loads, closure.read_text().splitlines())
        if r["side"] == "faulty" and r["gate"]["status"] == "MEMORY_REFERENCES_CLOSED"
    }
    return [
        r["case_id"]
        for r in rows
        if r["case_id"] in closed
        and r["status"] == "PREFIX_IDENTICAL"
        and r["prefix"]["prefix_step_count"] > 0
        and r["case_id"].startswith("customer_support/")
    ]


def check_pins(freeze):
    for name, want in freeze["pins"].items():
        assert diagnose.sha(Path(name).read_bytes()) == want, name


def prepare():
    cases = inventory()
    assert len(cases) == 40
    _, _, _, _, _, binding = diagnose.preparation(PROJECT)
    pins = {}
    for directory in (SELECTOR, BASE / "2026-10-27-cutoff-state-availability-001"):
        pins[str(directory / "MANIFEST.json")] = diagnose.sha(
            (directory / "MANIFEST.json").read_bytes()
        )
        for name, want in read(directory / "MANIFEST.json").items():
            assert diagnose.sha((directory / name).read_bytes()) == want
            pins[str(directory / name)] = want
    for name, item in binding["source_pins"].items():
        pins[str(PROJECT / "external/reading-010-memory-rollback" / name)] = item[
            "sha256"
        ]
    for path in (
        HERE / "audit.py",
        HERE / "PROTOCOL.md",
        selector.PRIOR / "baseline_v3.py",
    ):
        pins[str(path)] = diagnose.sha(path.read_bytes())
    freeze = {
        "cases": cases,
        "pins": pins,
        "selector_sha256": pins[str(SELECTOR / "reconcile.py")],
        "planned_cases": 40,
        "model_calls_reserved": 0,
        "native_repair_updates_reserved": 0,
    }
    check_pins(freeze)
    diagnose.write_json(HERE / "FREEZE.json", freeze)
    print(json.dumps({"prepared": True, "cases": 40, "pins": len(pins)}))


def one_case(evidence, offline, input_gate, case_id):
    reg = evidence.registry[case_id]
    driver = offline.driver
    steps, memories, session, _ = driver._load_and_validate_case_records(
        str(
            evidence.repo
            / "data/controlled_benchmark"
            / reg["paths"]["faulty_memories"]
        ),
        str(
            evidence.repo
            / "data/controlled_benchmark"
            / reg["paths"]["faulty_tracesteps"]
        ),
        str(evidence.repo / "data/controlled_benchmark" / reg["paths"]["session"]),
        reg["task_id"],
        sorted(reg["faulty_memory_ids"]),
    )
    assert (
        input_gate.check_input(reg["task_id"], steps, memories)["status"]
        == "MEMORY_REFERENCES_CLOSED"
    )
    graph = driver.build_dependency_graph(reg["task_id"], steps, memories, session)
    cutoff = next(
        i
        for i, s in enumerate(steps)
        if s["user_input_id"] == f"user_input_{len(session)}"
    )
    agent = offline.agent.ReactAgent({}, {"domain": reg["domain"]})
    agent.task_id = reg["task_id"]
    offline.executor._reduce_agent_state(
        agent, graph, {}, steps, memories, session, 0, cutoff
    )
    records = agent.memory_store.get_memories()
    visible = sorted(
        [
            {"memory_id": m["memory_id"], "content": m["content"]}
            for m in records
            if m["status"] == "active"
        ],
        key=lambda m: m["memory_id"],
    )
    literal = diagnose.independent_prefix(steps, memories, graph, session, cutoff, {})
    assert not literal["unsupported_conditions"]
    assert {
        m["memory_id"]: {
            "status": m["status"],
            "content_sha256": diagnose.sha(m["content"].encode()),
        }
        for m in records
    } == literal["memories"]
    projected = [
        {
            k: s[k]
            for k in (
                "step_id",
                "step_type",
                "tool_name",
                "tool_args",
                "prev_step_ids",
                "content",
            )
        }
        for s in steps[:cutoff]
        if s["step_type"] in ("tool_action", "tool_observation")
    ]
    result = selector.select(visible, projected)
    selected = {r["memory_id"] for r in result["selected"]}
    consistent = set(result["consistent_ids"])
    abstained = {r["memory_id"] for r in result["abstentions"]}
    all_ids = {m["memory_id"] for m in visible}
    assert (
        selected | consistent | abstained == all_ids
        and not selected & consistent
        and not selected & abstained
        and not consistent & abstained
    )
    roots = set(reg["faulty_memory_ids"])
    active_roots = roots & all_ids
    return {
        "case_id": case_id,
        "status": "COMPLETE",
        "task_id": reg["task_id"],
        "fault_class": case_id.split("/")[1],
        "cutoff": steps[cutoff]["step_id"],
        "prefix_steps": cutoff,
        "native_records": len(records),
        "active_records": len(visible),
        "visible_sha256": diagnose.version(visible),
        "projected_steps_sha256": diagnose.version(projected),
        "selection": result,
        "planted_root_ids": sorted(roots),
        "active_planted_root_ids": sorted(active_roots),
        "root_partition": {
            "selected": sorted(active_roots & selected),
            "field_consistent": sorted(active_roots & consistent),
            "abstained": sorted(active_roots & abstained),
        },
        "selected_outside_planted_roots": sorted(selected - roots),
    }


def summarize(rows):
    complete = [r for r in rows if r["status"] == "COMPLETE"]
    result = {
        "planned": len(rows),
        "complete": len(complete),
        "errors": len(rows) - len(complete),
        "cases_with_selection": sum(bool(r["selection"]["selected"]) for r in complete),
        "selected_memory_records": sum(
            len(r["selection"]["selected"]) for r in complete
        ),
        "selected_planted_roots": sum(
            len(r["root_partition"]["selected"]) for r in complete
        ),
        "selected_outside_planted_roots": sum(
            len(r["selected_outside_planted_roots"]) for r in complete
        ),
        "active_planted_roots": sum(
            len(r["active_planted_root_ids"]) for r in complete
        ),
        "field_consistent_planted_roots": sum(
            len(r["root_partition"]["field_consistent"]) for r in complete
        ),
        "abstained_planted_roots": sum(
            len(r["root_partition"]["abstained"]) for r in complete
        ),
        "abstention_reasons": dict(
            Counter(
                a["reason"] for r in complete for a in r["selection"]["abstentions"]
            )
        ),
    }
    return result


def execute():
    freeze = read(HERE / "FREEZE.json")
    check_pins(freeze)
    assert inventory() == freeze["cases"]
    output = HERE / "run-001"
    output.mkdir(exist_ok=False)
    diagnose.write_json(
        output / "CLAIM.json",
        {
            "state": "consumed",
            "freeze_sha256": diagnose.sha((HERE / "FREEZE.json").read_bytes()),
        },
    )
    _, _, trace, input_gate, evidence, _ = diagnose.preparation(PROJECT)
    offline = trace.OfflineBoundary()
    offline.install(evidence.repo)
    rows = []
    with (output / "CASES.jsonl").open("x") as stream:
        for case_id in freeze["cases"]:
            try:
                row = one_case(evidence, offline, input_gate, case_id)
            except Exception as error:
                row = {
                    "case_id": case_id,
                    "status": "ERROR",
                    "error_type": type(error).__name__,
                }
            rows.append(row)
            stream.write(json.dumps(row, sort_keys=True) + "\n")
            stream.flush()
    assert not offline.attempts
    evidence.recheck()
    check_pins(freeze)
    by_class = defaultdict(list)
    for row in rows:
        by_class[row["case_id"].split("/")[1]].append(row)
    complete = [r for r in rows if r["status"] == "COMPLETE"]
    witnesses = {}
    rules = {
        "outside_root": lambda r: bool(r["selected_outside_planted_roots"]),
        "root_abstained": lambda r: bool(r["root_partition"]["abstained"]),
        "root_selected_non003": lambda r: (
            bool(r["root_partition"]["selected"])
            and r["task_id"] != "customer_support_task_003"
        ),
    }
    for name, rule in rules.items():
        witnesses[name] = next((r["case_id"] for r in complete if rule(r)), None)
    result = {
        "passed": len(complete) == 40,
        "summary": summarize(rows),
        "by_class": {name: summarize(group) for name, group in by_class.items()},
        "witnesses": witnesses,
        "model_calls": 0,
        "tokenizations": 0,
        "native_repair_updates": 0,
        "paid_compute": 0,
        "scope": "mechanical root-ID agreement and selective field reach; no semantic precision/efficacy claim",
    }
    diagnose.write_json(output / "RESULTS.json", result)
    print(json.dumps(result, indent=2), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("prepare", "execute"))
    {"prepare": prepare, "execute": execute}[parser.parse_args().mode]()
