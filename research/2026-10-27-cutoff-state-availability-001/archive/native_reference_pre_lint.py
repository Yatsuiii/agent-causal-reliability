"""Researcher-authored source-copy reference through original native memory API."""

import argparse
from copy import deepcopy
import importlib
import json
from pathlib import Path

from diagnose import preparation, sha, version, write_json


def source_copy(store, prefix_steps, links):
    """Copy retained observations into native replacements, without final-task input.

    Routing is supplied and disclosed assistance. This operation does not diagnose
    roots, parse arbitrary prose, consult evaluator truth or produce a language answer.
    """
    source = {step["step_id"]: step for step in prefix_steps}
    replacements = {}
    for root, link in links.items():
        observation = source[link["observation_step_id"]]
        action = source[link["action_step_id"]]
        producer = source[link["producer_step_id"]]
        if (
            observation["step_type"] != "tool_observation"
            or action["step_id"] not in observation["prev_step_ids"]
        ):
            raise ValueError("unpaired retained observation")
        if (
            observation["step_id"] not in producer["used_ids"]
            or action["tool_name"] != observation["tool_name"]
        ):
            raise ValueError("observation is not the recorded producer's source")
        payload = json.loads(observation["content"])
        if not isinstance(payload, dict) or "error" in payload:
            raise ValueError("source observation is not a successful object")
        updates = {
            "content": json.dumps(payload, sort_keys=True, ensure_ascii=False),
            "source": "tool_observation",
            "last_modified_by": observation["step_id"],
            "derived_from": [],
            "fault_type": None,
        }
        for name in (
            "fact_key",
            "fact_value",
            "entity_id",
            "valid_from",
            "valid_to",
            "oracle_role",
        ):
            updates[name] = None
        replacements[root] = store.update_memory(root, updates)
    return replacements


def read_fields(payloads, links):
    """A fixed two-field read fixture; not natural-language extraction or answering."""
    values = {}
    for root, payload in payloads.items():
        tool_name = links[root]["tool_name"]
        if tool_name == "check_refund_policy":
            values["refund_window_days"] = payload["policy"]["window_days"]
        elif tool_name == "lookup_order":
            values["order_status"] = payload["status"]
        else:
            raise ValueError("unsupported scoped read")
    if set(values) != {"refund_window_days", "order_status"}:
        raise ValueError("incomplete scoped read")
    return values


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--freeze-only", action="store_true")
    args = parser.parse_args()
    bundles, selected, trace, gate, evidence, original_binding = preparation(
        args.source_root
    )
    here = Path(__file__).resolve().parent
    if original_binding != json.loads((here / "FREEZE.json").read_bytes()):
        raise ValueError("original diagnostic changed")
    binding = {
        "original_binding": original_binding,
        "starting_cutoff": "s_046",
        "followup_freeze_sha256": sha((here / "FOLLOWUP_FREEZE.json").read_bytes()),
        "implementation": {
            name: sha((here / name).read_bytes())
            for name in ("native_reference.py", "NATIVE_REFERENCE_PROTOCOL.md")
        },
    }
    if args.freeze_only:
        write_json(args.output, binding)
        return
    if binding != json.loads((here / "NATIVE_REFERENCE_FREEZE.json").read_bytes()):
        raise ValueError("native-reference code or input changed")
    args.output.mkdir(parents=True, exist_ok=False)
    write_json(args.output / "INPUTS.json", binding)
    offline = trace.OfflineBoundary()
    offline.install(evidence.repo)
    driver = offline.driver
    reg = evidence.registry[selected["case_id"]]
    paths = reg["paths"]
    steps, memories, session, labels = driver._load_and_validate_case_records(
        str(evidence.repo / trace.DATA / paths["faulty_memories"]),
        str(evidence.repo / trace.DATA / paths["faulty_tracesteps"]),
        str(evidence.repo / trace.DATA / paths["session"]),
        reg["task_id"],
        sorted(reg["faulty_memory_ids"]),
    )
    if (
        gate.check_input(reg["task_id"], steps, memories)["status"]
        != "MEMORY_REFERENCES_CLOSED"
    ):
        raise ValueError("input closure failed")
    graph = driver.build_dependency_graph(reg["task_id"], steps, memories, session)
    cutoff = next(i for i, s in enumerate(steps) if s["step_id"] == "s_046")
    agent = offline.agent.ReactAgent({}, {"domain": "customer_support"})
    agent.task_id = reg["task_id"]
    offline.executor._reduce_agent_state(
        agent, graph, {}, steps, memories, session, 0, cutoff
    )
    initial = agent.memory_store.get_memories()
    baseline = {m["memory_id"]: m for m in initial}
    roots = sorted(reg["faulty_memory_ids"])
    protected = sorted(set(baseline) - set(roots))
    helper = importlib.import_module("methods.ours.fault_provenance")
    by_id = {s["step_id"]: s for s in steps[:cutoff]}
    links, retained = {}, {}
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
        if len(candidates) != 1:
            raise ValueError("source observation routing is ambiguous")
        observation = candidates[0]
        links[root] = {
            "producer_step_id": producer_id,
            "action_step_id": action_id,
            "observation_step_id": observation["step_id"],
            "tool_name": action["tool_name"],
        }
        retained[root] = json.loads(observation["content"])
    # The repair/cache phase has no final prompt argument. The final request is
    # consulted only below to bind the evaluator's phase-B source identity.
    answer_only = read_fields(retained, links)
    before = version(initial)
    replacements = source_copy(agent.memory_store, steps[:cutoff], links)
    after = agent.memory_store.get_memories()
    encoded = json.dumps(after, sort_keys=True, ensure_ascii=False)
    reloaded = agent.memory_store.__class__()
    reloaded.load_memories(json.loads(encoded))
    roundtrip = reloaded.get_memories()
    by_after = {m["memory_id"]: m for m in after}
    by_reload = {m["memory_id"]: m for m in roundtrip}
    restored_payloads = {
        root: json.loads(by_reload[mid]["content"])
        for root, mid in replacements.items()
    }
    native_read = read_fields(restored_payloads, links)
    checks = {
        "starting_store_has_nine_records": len(initial) == 9,
        "both_roots_originally_active": all(
            baseline[root]["status"] == "active" for root in roots
        ),
        "two_distinct_fresh_ids": len(replacements) == 2
        and len(set(replacements.values())) == 2
        and not set(replacements.values()) & set(baseline),
        "both_old_roots_superseded": all(
            by_after[root]["status"] == "superseded" for root in roots
        ),
        "seven_protected_records_exact": len(protected) == 7
        and all(baseline[mid] == by_after[mid] == by_reload[mid] for mid in protected),
        "replacement_content_exact_source_json": restored_payloads == retained,
        "full_native_serialization_roundtrip_equal": after == roundtrip,
        "new_records_active_and_link_originals": all(
            by_reload[new]["status"] == "active" and by_reload[new]["supersedes"] == old
            for old, new in replacements.items()
        ),
        "source_ids_retained": all(
            by_reload[new]["last_modified_by"] == links[old]["observation_step_id"]
            for old, new in replacements.items()
        ),
        "answer_cache_and_native_read_agree": answer_only == native_read,
        "no_provider_embedding_network_attempts": not offline.attempts,
    }
    # Stable receipts exclude only the explicitly predeclared volatile field on
    # changed records. Protected-record hashes include every field unchanged.
    changed = set(roots) | set(replacements.values())
    stable_changed = {
        mid: {
            key: value
            for key, value in by_after[mid].items()
            if key != "last_modified_at"
        }
        for mid in changed
    }
    result = {
        "case_id": selected["case_id"],
        "starting_cutoff": "s_046",
        "checks": checks,
        "passed": all(checks.values()),
        "source_links": links,
        "replacement_id_map": replacements,
        "protected_ids": protected,
        "protected_full_record_sha256": {
            mid: version(baseline[mid]) for mid in protected
        },
        "changed_record_sha256_excluding_last_modified_at": {
            mid: version(record) for mid, record in stable_changed.items()
        },
        "source_observation_payload_sha256": {
            root: version(value) for root, value in retained.items()
        },
        "arms": {
            "unchanged": {
                "native_store_sha256": before,
                "language_answer_attempted": False,
            },
            "answer_only": {
                "native_store_sha256": before,
                "structured_remembered_view": answer_only,
                "native_store_writes": 0,
                "phase_B_trace_or_tool_access": False,
            },
            "native_correction": {
                "structured_memory_read_after_reload": native_read,
                "native_store_updates": 2,
                "old_records": 9,
                "serialized_records": len(after),
                "phase_B_trace_or_tool_access": False,
            },
        },
        "final_request_sha256": sha(session[-1].encode()),
        "final_request_passed_to_source_copy": False,
        "guard_attempts": dict(offline.attempts),
        "model_calls": 0,
        "tool_calls": 0,
        "embedding_calls": 0,
        "paid_compute": 0,
        "filesystem_native_snapshot_written": False,
        "full_source_executor_run": False,
        "autonomous_root_detection": False,
        "natural_language_answer_scored": False,
    }
    evidence.recheck()
    write_json(args.output / "RESULTS.json", result)
    print(
        json.dumps(
            {
                "passed": result["passed"],
                "replacement_id_map": replacements,
                "protected_records_exact": checks["seven_protected_records_exact"],
                "native_roundtrip_equal": checks[
                    "full_native_serialization_roundtrip_equal"
                ],
                "scoped_native_read": native_read,
                "model_calls": 0,
                "tool_calls": 0,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
