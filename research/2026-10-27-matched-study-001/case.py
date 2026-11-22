"""Reconstruct the selected native state and supplied source correction in RAM."""

from decimal import Decimal
import importlib
import json
from pathlib import Path
import sys

import baseline
import baseline_v2
import baseline_v3
import request_gate

HERE = Path(__file__).resolve().parent
PROJECT = request_gate.calibration.PROJECT
PRIOR = HERE.parent / "2026-10-27-cutoff-state-availability-001"
sys.path.insert(0, str(PRIOR))
import diagnose  # noqa: E402
import native_reference  # noqa: E402

INSTRUCTION = (
    "Answer the user's request using only the active remembered records below. "
    "Use the order explicitly named by the user. Do not use outside knowledge, "
    "tools, assumed policies or missing facts. If a requested value is absent or "
    "conflicting for that order, use null. Return exactly one JSON object with "
    "keys order_status (string or null), order_total (number or null), and "
    "evidence_memory_ids (a unique list of displayed memory IDs explicitly "
    "supporting the returned values). Do not add explanations or other keys."
)


def materialize():
    for freeze in (
        "DESIGN_FREEZE.json",
        "BASELINE_V2_FREEZE.json",
        "BASELINE_V3_FREEZE.json",
    ):
        for name, expected in json.loads((HERE / freeze).read_bytes()).items():
            assert diagnose.sha((HERE / name).read_bytes()) == expected, name
    for name, expected in json.loads((PRIOR / "MANIFEST.json").read_bytes()).items():
        assert diagnose.sha((PRIOR / name).read_bytes()) == expected
    selection = json.loads((HERE / "SELECTION.json").read_bytes())
    exposure = json.loads((HERE / "EXPOSURE.json").read_bytes())
    for name, expected in exposure["pins"].items():
        assert diagnose.sha(Path(name).read_bytes()) == expected
    _, _, trace, input_gate, evidence, source_binding = diagnose.preparation(PROJECT)
    reg = evidence.registry[selection["case_id"]]
    assert reg["task_id"] not in exposure["root_ids_excluded"]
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
    expected = diagnose.independent_prefix(steps, memories, graph, session, cutoff, {})
    assert not expected["unsupported_conditions"]
    actual = {
        m["memory_id"]: {
            "status": m["status"],
            "content_sha256": diagnose.sha(m["content"].encode()),
        }
        for m in initial
    }
    assert actual == expected["memories"]
    roots = sorted(reg["faulty_memory_ids"])
    assert len(roots) == 1
    before = {m["memory_id"]: m for m in initial}
    protected = sorted(set(before) - set(roots))
    helper = importlib.import_module("methods.ours.fault_provenance")
    by_id = {s["step_id"]: s for s in prefix}
    links, source = {}, {}
    for root in roots:
        producer_id = driver.find_producing_step(graph, root)
        action_id = helper.find_tool_action_for_observation(graph, producer_id)
        action = by_id[action_id]
        candidates = [
            by_id[sid]
            for sid in by_id[producer_id]["used_ids"]
            if sid in by_id
            and by_id[sid]["step_type"] == "tool_observation"
            and action_id in by_id[sid]["prev_step_ids"]
        ]
        assert len(candidates) == 1 and action["tool_name"] == "lookup_order"
        observation = candidates[0]
        payload = json.loads(observation["content"])
        assert isinstance(payload, dict) and "error" not in payload
        assert payload["order_id"] in session[-1]
        same_order = [
            json.loads(s["content"])
            for s in prefix
            if s["step_type"] == "tool_observation"
            and s["tool_name"] == "lookup_order"
            and json.loads(s["content"]).get("order_id") == payload["order_id"]
        ]
        assert same_order and all(
            (p["status"], p["total"]) == (payload["status"], payload["total"])
            for p in same_order
        )
        links[root] = {
            "producer_step_id": producer_id,
            "action_step_id": action_id,
            "observation_step_id": observation["step_id"],
            "tool_name": action["tool_name"],
        }
        source[root] = payload
    truth = {
        "order_status": source[roots[0]]["status"],
        "order_total": source[roots[0]]["total"],
    }
    replacements = native_reference.source_copy(agent.memory_store, prefix, links)
    after = agent.memory_store.get_memories()
    reloaded = agent.memory_store.__class__()
    reloaded.load_memories(json.loads(json.dumps(after)))
    corrected = reloaded.get_memories()
    assert corrected == after
    corrected_by_id = {m["memory_id"]: m for m in corrected}
    assert all(before[mid] == corrected_by_id[mid] for mid in protected)
    for root, new in replacements.items():
        assert (
            before[root]["status"] == "active"
            and corrected_by_id[root]["status"] == "superseded"
        )
        assert (
            corrected_by_id[new]["status"] == "active"
            and corrected_by_id[new]["supersedes"] == root
        )
        assert json.loads(corrected_by_id[new]["content"]) == source[root]
    payloads, views, baselines, summaries = {}, {}, {}, {}
    for arm, records in (("before", initial), ("after", corrected)):
        view = sorted(
            [
                {"memory_id": m["memory_id"], "content": m["content"]}
                for m in records
                if m["status"] == "active"
            ],
            key=lambda m: m["memory_id"],
        )
        views[arm] = view
        baselines[arm] = {
            "unscoped_v1": baseline.extract(view),
            "scoped_v2": baseline_v2.extract(view, session[-1]),
            "primary_v3": baseline_v3.extract(view, session[-1]),
        }
        payload = json.dumps(
            {
                "instruction": INSTRUCTION,
                "remembered_records": view,
                "user_request": session[-1],
            },
            sort_keys=True,
            ensure_ascii=False,
        ).encode()
        assert b"<|im_start|>" not in payload and b"<|im_end|>" not in payload
        payloads[arm] = payload
        summaries[arm] = {
            "active_ids": [m["memory_id"] for m in view],
            "active_records_sha256": diagnose.version(view),
            "payload_sha256": diagnose.sha(payload),
        }
    before_values = baseline_v3.extract(
        [{"memory_id": roots[0], "content": before[roots[0]]["content"]}], session[-1]
    )["response"]
    assert before_values["order_status"] != truth["order_status"]
    assert Decimal(str(before_values["order_total"])) != Decimal(
        str(truth["order_total"])
    )
    assert not offline.attempts
    evidence.recheck()
    receipt = {
        "case_id": selection["case_id"],
        "task_id": reg["task_id"],
        "cutoff_step_id": steps[cutoff]["step_id"],
        "prefix_steps": cutoff,
        "initial_records": len(initial),
        "protected_records": len(protected),
        "active_records": len(views["before"]),
        "protected_full_hashes": {
            mid: diagnose.version(before[mid]) for mid in protected
        },
        "source_links": links,
        "replacement_ids": replacements,
        "truth": truth,
        "displayed_values": {
            "before": {k: before_values[k] for k in truth},
            "after": truth,
        },
        "support_ids": {
            "before": {k: roots[0] for k in truth},
            "after": {k: replacements[roots[0]] for k in truth},
        },
        "source_pins": source_binding["source_pins"],
        "source_revision": source_binding["source_revision"],
        "source_payload_sha256": {
            root: diagnose.version(value) for root, value in source.items()
        },
        "baselines": baselines,
        "input_summaries": summaries,
        "checks": {
            "input_closed": True,
            "independent_prefix_equal": True,
            "paired_source_unambiguous": True,
            "both_corrupted_fields_differ": True,
            "protected_exact": True,
            "native_roundtrip_exact": True,
            "offline_no_model_tool_calls": True,
        },
    }
    return payloads, summaries, receipt


if __name__ == "__main__":
    _, _, receipt = materialize()
    diagnose.write_json(HERE / "SOURCE_CHECK.json", receipt)
    print(
        json.dumps(
            {
                k: receipt[k]
                for k in (
                    "case_id",
                    "cutoff_step_id",
                    "initial_records",
                    "active_records",
                    "truth",
                    "displayed_values",
                    "baselines",
                    "checks",
                )
            },
            indent=2,
        )
    )
