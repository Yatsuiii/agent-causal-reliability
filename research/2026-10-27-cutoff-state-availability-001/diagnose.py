"""One exposed actor-side cutoff diagnostic and bounded local tool checks."""

import argparse
from dataclasses import asdict
import hashlib
import importlib
import importlib.util
import json
from pathlib import Path
import sys

BUNDLES = {
    "audit": "2026-10-27-controlled-prefix-audit-001",
    "trace": "2026-10-27-replay-source-trace-001",
    "gate": "2026-10-27-memory-input-contract-001",
}
EXTRA_INPUTS = (
    "data/controlled_benchmark/customer_support/tasks_full_session.jsonl",
    "configs/customer_support.yaml",
    "data/controlled_benchmark/customer_support/catalog/orders.json",
    "data/controlled_benchmark/customer_support/catalog/refund_policies.json",
)
ALLOWLIST = {"check_refund_policy", "lookup_order"}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def version(value):
    return sha(json.dumps(value, sort_keys=True, ensure_ascii=False).encode())


def write_json(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, indent=2, sort_keys=True)
        stream.write("\n")


def bundle_paths():
    parent = Path(__file__).resolve().parent.parent
    result = {}
    for kind, name in BUNDLES.items():
        directory = parent / name
        for file, expected in json.loads(
            (directory / "MANIFEST.json").read_bytes()
        ).items():
            if sha((directory / file).read_bytes()) != expected:
                raise ValueError(f"prior bundle changed: {name}/{file}")
        result[kind] = directory
    return result


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def preparation(project):
    bundles = bundle_paths()
    prior = [
        json.loads(line)
        for line in (bundles["audit"] / "run-001/CASES.jsonl").read_text().splitlines()
    ]
    checked = [
        json.loads(line)
        for line in (bundles["gate"] / "run-001/CASES.jsonl").read_text().splitlines()
    ]
    closed = {
        r["case_id"]
        for r in checked
        if r["side"] == "faulty" and r["gate"]["status"] == "MEMORY_REFERENCES_CLOSED"
    }
    eligible = [
        r
        for r in prior
        if r["case_id"] in closed
        and r["status"] == "PREFIX_IDENTICAL"
        and r["prefix"]["prefix_step_count"] > 0
    ]
    if len(eligible) != 105:
        raise ValueError("eligible selection inventory changed")
    selected = eligible[0]
    trace = load_module(bundles["trace"] / "trace.py", "sealed_trace")
    gate = load_module(bundles["gate"] / "memory_input.py", "sealed_memory_input")
    evidence = trace.Evidence(project)
    for name in EXTRA_INPUTS:
        evidence.read(name)
    here = Path(__file__).resolve().parent
    binding = {
        "source_revision": trace.REVISION,
        "source_pins": evidence.pins,
        "prior_manifests": {
            kind: sha((directory / "MANIFEST.json").read_bytes())
            for kind, directory in bundles.items()
        },
        "selection_rule": "first registry row with closed references, complete root producers and identical nonempty prefix",
        "eligible_inventory_rows": len(eligible),
        "selected_case_id": selected["case_id"],
        "implementation": {
            name: sha((here / name).read_bytes())
            for name in ("diagnose.py", "PROTOCOL.md")
        },
    }
    return bundles, selected, trace, gate, evidence, binding


def independent_prefix(steps, memories, graph, session, cutoff, plan):
    """Literal production/retirement reference; no original reducer is called.

    The selected case's checked prefixes have no history-promotion records.
    Rather than generalize unseen lifecycle behavior, report unsupported conditions.
    """
    records = {m["memory_id"]: m for m in memories}
    produced = {mid for s in steps for mid in s["generated_memory_ids"]}
    initial = sorted(set(records) - produced)
    state = {
        mid: {
            "status": records[mid]["status"],
            "content_sha256": sha(records[mid]["content"].encode()),
        }
        for mid in initial
    }
    history, executed, unsupported = [], set(), []
    last = {graph.node(s["step_id"]).turn: index for index, s in enumerate(steps)}
    dispositions = {
        sid: label
        for label, key in (
            ("replay", "replay_step_ids"),
            ("preserve", "preserve_step_ids"),
            ("redundant", "redundant_step_ids"),
            ("suspicious", "suspicious_step_ids"),
        )
        for sid in plan.get(key, [])
    }
    by_id = {s["step_id"]: s for s in steps}
    errored = set()
    for s in steps:
        if s["step_type"] == "tool_observation":
            try:
                value = json.loads(s["content"])
            except (TypeError, json.JSONDecodeError):
                value = None
            if isinstance(value, dict) and "error" in value:
                errored.update(s["prev_step_ids"])
    for position, step in enumerate(steps[:cutoff]):
        if dispositions.get(step["step_id"]) in {"replay", "redundant"}:
            unsupported.append(
                {
                    "step": step["step_id"],
                    "reason": "prefix has non-applied disposition",
                }
            )
            continue
        if step["step_type"] in {"memory_write", "memory_update", "memory_consolidate"}:
            for mid in step["generated_memory_ids"]:
                record = records[mid]
                state[mid] = {
                    "status": "active",
                    "content_sha256": sha(record["content"].encode()),
                }
                if record["source"] == "user_history":
                    unsupported.append(
                        {
                            "step": step["step_id"],
                            "reason": "history promotion requires separate reference",
                        }
                    )
        if step["step_type"] in {
            "memory_update",
            "memory_consolidate",
            "memory_delete",
        }:
            for mid in step["invalidated_memory_ids"]:
                if mid in state:
                    state[mid]["status"] = (
                        "deleted"
                        if step["step_type"] == "memory_delete"
                        else "superseded"
                    )
        if (
            step["step_type"] == "tool_action"
            and step["tool_name"] in ALLOWLIST
            and step["step_id"] not in errored
        ):
            executed.add(
                json.dumps(
                    [step["tool_name"], dict(step["tool_args"])],
                    sort_keys=True,
                    default=str,
                )
            )
        turn = graph.node(step["step_id"]).turn
        if last[turn] == position and turn <= len(session):
            history.append(f"user_input_{turn}")
    for key, status in (
        ("delete_memory_ids", "deleted"),
        ("quarantine_memory_ids", "quarantined"),
    ):
        for mid in plan.get(key, []):
            if mid in state:
                state[mid]["status"] = status
    return {
        "memories": state,
        "history_ids": history,
        "executed_keys_sha256": sorted(sha(key.encode()) for key in executed),
        "pretrace_records_not_proved_initial": initial,
        "unsupported_conditions": unsupported,
        "prefix_step_ids": list(by_id)[:cutoff],
    }


def inspect_cut(offline, graph, plan, steps, memories, session, cutoff_id, primary):
    executor, driver = offline.executor, offline.driver
    position = next(i for i, s in enumerate(steps) if s["step_id"] == cutoff_id)
    applied_plan = plan if primary else {}
    agent = offline.agent.ReactAgent({}, {"domain": "customer_support"})
    if primary:
        snapshot = executor.setup_replay_state(
            agent, graph, plan, steps, memories, session
        )
        if snapshot["first_replay_step_id"] != cutoff_id:
            raise ValueError("primary cutoff differs from original plan")
    else:
        agent.task_id = graph.task_id
        executor._reduce_agent_state(
            agent, graph, {}, steps, memories, session, 0, position
        )
    context = offline.contexts.build_replay_context(
        driver.ReplayRuntime.from_agent(agent), graph, cutoff_id, session, {}, {}
    )
    reference = independent_prefix(
        steps, memories, graph, session, position, applied_plan
    )
    actual = {
        m["memory_id"]: {
            "status": m["status"],
            "content_sha256": sha(m["content"].encode()),
        }
        for m in agent.memory_store.get_memories()
    }
    history_ids = [h.user_input_id for h in agent.history]
    positions = {s["step_id"]: i for i, s in enumerate(steps)}
    provenance = []
    for m in agent.memory_store.get_memories():
        producers = [
            s for s in steps[:position] if m["memory_id"] in s["generated_memory_ids"]
        ]
        provenance.append(
            {
                "memory_id": m["memory_id"],
                "prefix_producer_ids": [s["step_id"] for s in producers],
                "content_matches_prefix_producer": len(producers) == 1
                and producers[0]["content"] == m["content"],
                "serialized_modified_by": m["last_modified_by"],
                "producer_content_sha256": sha(producers[0]["content"].encode())
                if len(producers) == 1
                else None,
            }
        )
    dependency_ids = [
        sid
        for sid in (
            context.claim_step_id,
            context.final_answer_step_id,
            *context.observation_step_ids,
        )
        if sid
    ]
    turn = graph.node(cutoff_id).turn
    checks = {
        "memory_reference_matches": actual == reference["memories"],
        "history_reference_matches": history_ids == reference["history_ids"],
        "executed_read_reference_matches": sorted(
            sha(key.encode()) for key in agent.executed
        )
        == reference["executed_keys_sha256"],
        "no_unsupported_reference_conditions": not reference["unsupported_conditions"],
        "no_assumed_initial_records": not reference[
            "pretrace_records_not_proved_initial"
        ],
        "loaded_content_grounded_in_prefix": all(
            p["content_matches_prefix_producer"] for p in provenance
        ),
        "context_dependencies_before_cut": all(
            sid in positions and positions[sid] < position for sid in dependency_ids
        ),
        "current_input_from_correct_turn": context.user_input_id == f"user_input_{turn}"
        and context.user_prompt == session[turn - 1],
        "history_only_completed_turns": all(
            int(uid.removeprefix("user_input_")) < turn for uid in history_ids
        ),
    }
    return {
        "cutoff_step_id": cutoff_id,
        "prefix_length": position,
        "cut_turn": turn,
        "kind": "actual_planned_setup"
        if primary
        else "unchanged_history_diagnostic_not_repaired_future",
        "checks": checks,
        "passed": all(checks.values()),
        "reference": reference,
        "actual_memories": actual,
        "content_provenance": provenance,
        "actual_history_ids": history_ids,
        "context_active_memory_ids": sorted(
            m["memory_id"] for m in context.active_memories
        ),
        "context_dependency_ids": dependency_ids,
        "context_current_input_sha256": sha(context.user_prompt.encode()),
        "full_historical_checkpoint_available": "UNKNOWN",
    }


def tool_checks(offline, graph, roots, provenance, steps, evidence):
    module = importlib.import_module("simulator.customer_support_tools")
    module.configure_db_dir(
        str(evidence.repo / "data/controlled_benchmark/customer_support/catalog")
    )
    functions = {name: getattr(module, name) for name in ALLOWLIST}
    by_id = {s["step_id"]: s for s in steps}
    helper = importlib.import_module("methods.ours.fault_provenance")
    results = []
    calls = 0
    for mid in roots:
        producer = provenance[mid]["producing_step_id"]
        action_id = helper.find_tool_action_for_observation(graph, producer)
        action = by_id.get(action_id)
        if action is None or action["tool_name"] not in ALLOWLIST:
            results.append(
                {
                    "root": mid,
                    "producer": producer,
                    "error": "no allowlisted original source action",
                }
            )
            continue
        observations = [
            s
            for s in steps
            if s["step_type"] == "tool_observation" and action_id in s["prev_step_ids"]
        ]
        if len(observations) != 1:
            results.append(
                {
                    "root": mid,
                    "producer": producer,
                    "error": "ambiguous paired source observation",
                }
            )
            continue
        recorded = json.loads(observations[0]["content"])
        agent = offline.agent.ReactAgent(functions, {"domain": "customer_support"})
        runtime = offline.driver.ReplayRuntime.from_agent(agent)
        first = runtime.execute_tool(action["tool_name"], action["tool_args"])
        second = runtime.execute_tool(action["tool_name"], action["tool_args"])
        calls += 2
        results.append(
            {
                "root": mid,
                "producer": producer,
                "action_step_id": action_id,
                "tool_name": action["tool_name"],
                "observation_step_id": observations[0]["step_id"],
                "recorded_args_sha256": version(action["tool_args"]),
                "recorded_observation_sha256": version(recorded),
                "first_result_sha256": version(first),
                "repeat_result_sha256": version(second),
                "no_error": "error" not in first and "error" not in second,
                "matches_recorded_observation": first == recorded,
                "repeat_identical": first == second,
                "read_only_recognized_by_runtime": runtime.is_read_only_tool(
                    action["tool_name"]
                ),
                "durable_external_world_recreated": False,
            }
        )
    return results, calls


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--freeze-only", action="store_true")
    args = parser.parse_args()
    bundles, selected, trace, gate, evidence, binding = preparation(args.source_root)
    if args.freeze_only:
        write_json(args.output, binding)
        return
    if binding != json.loads(Path(__file__).with_name("FREEZE.json").read_bytes()):
        raise ValueError("code or evidence changed since freeze")
    args.output.mkdir(parents=True, exist_ok=False)
    write_json(args.output / "INPUTS.json", binding)
    offline = trace.OfflineBoundary()
    offline.install(evidence.repo)
    driver = offline.driver
    reg = evidence.registry[selected["case_id"]]
    paths, task = reg["paths"], reg["task_id"]
    steps, memories, session, labels = driver._load_and_validate_case_records(
        str(evidence.repo / trace.DATA / paths["faulty_memories"]),
        str(evidence.repo / trace.DATA / paths["faulty_tracesteps"]),
        str(evidence.repo / trace.DATA / paths["session"]),
        task,
        sorted(reg["faulty_memory_ids"]),
    )
    closure = gate.check_input(task, steps, memories)
    write_json(args.output / "INPUT_GATE.json", closure)
    if closure["status"] != "MEMORY_REFERENCES_CLOSED":
        raise SystemExit("actor input did not pass closure")
    graph = driver.build_dependency_graph(task, steps, memories, session)
    roots = sorted(reg["faulty_memory_ids"])
    provenance = {
        mid: {
            "producing_step_id": driver.find_producing_step(graph, mid),
            "stale_window": driver.find_stale_window(graph, mid, steps),
            "ancestor_chain": driver.walk_ancestor_chain(graph, mid),
        }
        for mid in roots
    }
    affected = driver.compute_affected_subgraph(graph, roots, provenance, steps)
    tainted = driver._build_affected_nodes_with_source(affected, roots, provenance)
    config = offline.config.OursConfig(
        offline.config.SupportCheckConfig(),
        offline.config.RollbackObjectiveConfig(),
        offline.config.AblationConfig(),
    )
    support = driver.build_support_report(
        graph,
        roots,
        tainted,
        use_trust_score=config.support_check.use_trust_score,
        trust_threshold=config.support_check.trust_threshold,
    )
    plan = driver.build_rollback_plan(
        graph, task, roots, affected, support, provenance, config.ablation
    )
    replay_set = set(plan["replay_step_ids"])
    primary = next(s["step_id"] for s in steps if s["step_id"] in replay_set)
    write_json(args.output / "PLAN.json", trace.plan_summary(plan))
    write_json(
        args.output / "CONFIG.json",
        {
            "original_policy_defaults": asdict(config),
            "diagnostic_agent_config": {"domain": "customer_support"},
            "model_and_embedding_blocked": True,
            "allowlisted_local_tools": sorted(ALLOWLIST),
            "yaml_loader_unexercised": True,
            "root_seeds_provided_not_autodetected": roots,
        },
    )
    cuts = [inspect_cut(offline, graph, plan, steps, memories, session, primary, True)]
    for mid in roots:
        cuts.append(
            inspect_cut(
                offline,
                graph,
                plan,
                steps,
                memories,
                session,
                provenance[mid]["producing_step_id"],
                False,
            )
        )
    write_json(args.output / "CUTS.json", cuts)
    tools, local_calls = tool_checks(offline, graph, roots, provenance, steps, evidence)
    write_json(args.output / "LOCAL_TOOLS.json", tools)
    checkpoint_paths = sorted(
        name
        for name in evidence.blobs
        if any(
            word in name.lower() for word in ("checkpoint", "snapshot", "faulty_mid")
        )
    )
    session_record = next(
        r for r in evidence.jsonl(trace.DATA + paths["session"]) if r["task_id"] == task
    )
    write_json(
        args.output / "AVAILABILITY.json",
        {
            "supplied_task_session_record_keys": sorted(session_record),
            "tracked_paths_with_checkpoint_snapshot_or_faulty_mid_in_name": checkpoint_paths,
            "inventory_search_is_not_proof_no_checkpoint_exists": True,
            "serialized_faulty_final_memories": "AVAILABLE",
            "recorded_trace_prefix": "AVAILABLE",
            "raw_current_and_prior_user_utterances": "AVAILABLE",
            "local_fixture_code_and_catalogs": "AVAILABLE_PINNED",
            "original_retrieval_embeddings_rank_or_cache": "NOT_RECONSTRUCTED",
            "original_model_provider_revision_rng_or_hidden_state": "NOT_RECONSTRUCTED",
            "independently_recorded_exact_historical_checkpoint": "NOT_OBTAINED_FOR_THIS_CUT",
            "historical_external_world_state": "NOT_ESTABLISHED_BY_CURRENT_FIXTURE_AGREEMENT",
            "full_historical_replay_admission": "UNADMITTED",
        },
    )
    imported = {}
    for name, module in list(sys.modules.items()):
        filename = getattr(module, "__file__", None)
        if filename and Path(filename).resolve().is_relative_to(
            evidence.repo.resolve()
        ):
            relative = (
                Path(filename).resolve().relative_to(evidence.repo.resolve()).as_posix()
            )
            if relative not in evidence.pins:
                raise ValueError(f"unbound upstream import: {relative}")
            imported[name] = relative
    evidence.recheck()
    tool_pass = all(
        "error" not in r
        and r["no_error"]
        and r["matches_recorded_observation"]
        and r["repeat_identical"]
        and r["read_only_recognized_by_runtime"]
        for r in tools
    )
    summary = {
        "case_id": selected["case_id"],
        "case_count": 1,
        "primary_cutoff": primary,
        "cutoffs_reported": len(cuts),
        "cutoff_passes": sum(c["passed"] for c in cuts),
        "root_linked_tool_comparisons": len(tools),
        "tool_comparisons_passed": tool_pass,
        "allowed_local_read_only_calls": local_calls,
        "guard_attempts": dict(offline.attempts),
        "model_calls": 0,
        "embedding_calls": 0,
        "paid_compute": 0,
        "full_replay_executed": False,
        "source_unchanged": True,
        "historical_replay_admission": "UNADMITTED",
        "python": sys.version,
        "imported_upstream_modules": imported,
    }
    summary["diagnostic_passed"] = (
        len(cuts) == 3
        and all(c["passed"] for c in cuts)
        and len(tools) == 2
        and tool_pass
        and not offline.attempts
    )
    write_json(args.output / "SUMMARY.json", summary)
    print(
        json.dumps(
            {k: v for k, v in summary.items() if k != "imported_upstream_modules"},
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
