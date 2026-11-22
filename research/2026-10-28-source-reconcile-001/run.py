"""One zero-model exposed-case selector/native-store check."""

import argparse
import json
from pathlib import Path
import sys

from reconcile import PRIOR, select

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(PRIOR))
import case  # noqa: E402


def read(path):
    return json.loads(Path(path).read_bytes())


def check_pins(freeze):
    for path, expected in freeze["pins"].items():
        assert case.request_gate.native.file_sha(path) == expected, path


def prepare():
    pins = dict(read(PRIOR / "REGISTRATION.json")["plans"]["before"]["pins"])
    pins[str(PRIOR / "MANIFEST.json")] = case.request_gate.native.file_sha(
        PRIOR / "MANIFEST.json"
    )
    for name, expected in read(PRIOR / "MANIFEST.json").items():
        assert case.request_gate.native.file_sha(PRIOR / name) == expected
        pins[str(PRIOR / name)] = expected
    for name in ("PROTOCOL.md", "reconcile.py", "run.py", "test_reconcile.py"):
        pins[str(HERE / name)] = case.request_gate.native.file_sha(HERE / name)
    freeze = {
        "pins": pins,
        "prior_manifest_sha256": pins[str(PRIOR / "MANIFEST.json")],
        "case_id": read(PRIOR / "SOURCE_CHECK.json")["case_id"],
        "model_calls_reserved": 0,
        "native_memory_updates_reserved": 1,
        "case_invocations_reserved": 1,
    }
    check_pins(freeze)
    case.diagnose.write_json(HERE / "FREEZE.json", freeze)
    print(json.dumps({"prepared": True, "pins": len(pins), "model_calls_reserved": 0}))


def execute():
    freeze = read(HERE / "FREEZE.json")
    check_pins(freeze)
    output = HERE / "run-001"
    output.mkdir(exist_ok=False)
    case.diagnose.write_json(
        output / "CLAIM.json",
        {
            "state": "consumed",
            "freeze_sha256": case.request_gate.native.file_sha(HERE / "FREEZE.json"),
        },
    )
    _, _, trace, input_gate, evidence, _ = case.diagnose.preparation(case.PROJECT)
    reg = evidence.registry[freeze["case_id"]]
    offline = trace.OfflineBoundary()
    offline.install(evidence.repo)
    driver = offline.driver
    steps, memories, session, _ = driver._load_and_validate_case_records(
        str(evidence.repo / trace.DATA / reg["paths"]["faulty_memories"]),
        str(evidence.repo / trace.DATA / reg["paths"]["faulty_tracesteps"]),
        str(evidence.repo / trace.DATA / reg["paths"]["session"]),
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
    prefix = steps[:cutoff]
    agent = offline.agent.ReactAgent({}, {"domain": reg["domain"]})
    agent.task_id = reg["task_id"]
    offline.executor._reduce_agent_state(
        agent, graph, {}, steps, memories, session, 0, cutoff
    )
    initial = agent.memory_store.get_memories()
    visible = sorted(
        [
            {"memory_id": m["memory_id"], "content": m["content"]}
            for m in initial
            if m["status"] == "active"
        ],
        key=lambda m: m["memory_id"],
    )
    paired_steps = [
        {
            key: s[key]
            for key in (
                "step_id",
                "step_type",
                "tool_name",
                "tool_args",
                "prev_step_ids",
                "content",
            )
        }
        for s in prefix
        if s["step_type"] in ("tool_action", "tool_observation")
    ]
    reference = read(PRIOR / "SOURCE_CHECK.json")
    assert (
        case.diagnose.version(visible)
        == read(PRIOR / "REGISTRATION.json")["inputs"]["before"][
            "active_records_sha256"
        ]
    )
    # The selector receives only these two projections, not reference/session/reg.
    decision = select(visible, paired_steps)
    case.diagnose.write_json(output / "SELECTION.json", decision)
    case.diagnose.write_json(
        output / "INPUT_HASHES.json",
        {
            "visible_memory_sha256": case.diagnose.version(visible),
            "paired_steps_sha256": case.diagnose.version(paired_steps),
            "visible_records": len(visible),
            "paired_steps": len(paired_steps),
            "selector_received_final_request": False,
            "selector_received_fault_or_oracle_fields": False,
            "selector_received_fault_root_list": False,
        },
    )
    chosen = decision["selected"]
    assert len(chosen) == 1
    links = {}
    for item in chosen:
        mid = item["memory_id"]
        links[mid] = {
            "producer_step_id": driver.find_producing_step(graph, mid),
            "action_step_id": item["action_step_id"],
            "observation_step_id": item["observation_step_id"],
            "tool_name": "lookup_order",
        }
    assert set(links) == set(reference["source_links"])
    assert links == reference["source_links"]
    old = {m["memory_id"]: m for m in initial}
    replacements = case.native_reference.source_copy(agent.memory_store, prefix, links)
    corrected = agent.memory_store.get_memories()
    restored = agent.memory_store.__class__()
    restored.load_memories(json.loads(json.dumps(corrected)))
    assert corrected == restored.get_memories()
    new = {m["memory_id"]: m for m in corrected}
    protected = sorted(set(old) - set(links))
    assert len(protected) == 11 and all(old[mid] == new[mid] for mid in protected)
    assert replacements == reference["replacement_ids"]
    after = sorted(
        [
            {"memory_id": m["memory_id"], "content": m["content"]}
            for m in corrected
            if m["status"] == "active"
        ],
        key=lambda m: m["memory_id"],
    )
    assert (
        case.diagnose.version(after)
        == read(PRIOR / "REGISTRATION.json")["inputs"]["after"]["active_records_sha256"]
    )
    assert not offline.attempts
    evidence.recheck()
    check_pins(freeze)
    result = {
        "passed": True,
        "case_id": freeze["case_id"],
        "selected_pairs": chosen,
        "consistent_ids": decision["consistent_ids"],
        "abstentions": decision["abstentions"],
        "selected_pair_matches_assisted_reference": True,
        "protected_full_record_hashes": {
            mid: case.diagnose.version(old[mid]) for mid in protected
        },
        "protected_records_exact": 11,
        "native_roundtrip_exact": True,
        "replacement_ids": replacements,
        "corrected_actor_visible_sha256": case.diagnose.version(after),
        "actor_visible_matches_admitted_corrected_arm": True,
        "selector_final_request_or_root_assistance": False,
        "model_calls": 0,
        "tokenizations": 0,
        "paid_compute": 0,
        "native_memory_updates": 1,
        "scope": "One exposed post-hoc ordinary development baseline; not held-out/autonomous generalization/C4",
    }
    case.diagnose.write_json(output / "RESULTS.json", result)
    print(json.dumps(result, indent=2), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("prepare", "execute"))
    {"prepare": prepare, "execute": execute}[parser.parse_args().mode]()
