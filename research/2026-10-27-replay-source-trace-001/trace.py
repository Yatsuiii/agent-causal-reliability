"""Run original deterministic source-contract functions, never a replay backend."""

import argparse
import ast
from collections import Counter
from dataclasses import asdict
import hashlib
import importlib
import json
import logging
from pathlib import Path
import subprocess
import sys
import types

REVISION = "713724491b9bbc6e55f0f9d8723da0eb0766ced7"
PRIOR_NAME = "2026-10-27-controlled-prefix-audit-001"
DATA = "data/controlled_benchmark/"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def write_json(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, indent=2, ensure_ascii=False, sort_keys=True)
        stream.write("\n")


class Evidence:
    """Bind upstream bytes and the previous sealed case-selection denominator."""

    def __init__(self, project):
        self.repo = project / "external/reading-010-memory-rollback"
        self.prior = Path(__file__).resolve().parent.parent / PRIOR_NAME
        self.prior_manifest = json.loads((self.prior / "MANIFEST.json").read_bytes())
        for name, expected in self.prior_manifest.items():
            if sha((self.prior / name).read_bytes()) != expected:
                raise ValueError(f"prior evidence changed: {name}")
        prior_freeze = json.loads((self.prior / "FREEZE.json").read_bytes())
        self.prior_cases = [
            json.loads(line)
            for line in (self.prior / "run-001/CASES.jsonl").read_text().splitlines()
        ]
        self.selected = [
            row
            for row in self.prior_cases
            if row["faulty"]["missing_used_memory_references"]
        ]
        if len(self.prior_cases) != 150 or len(self.selected) != 6:
            raise ValueError("expected 150 prior cases and six missing-reference cases")
        raw_tree = subprocess.run(
            [
                "git",
                "--no-optional-locks",
                "-C",
                str(self.repo),
                "ls-tree",
                "-r",
                "-z",
                REVISION,
            ],
            check=True,
            capture_output=True,
        ).stdout
        self.blobs = {}
        for entry in raw_tree.split(b"\0"):
            if entry:
                meta, name = entry.split(b"\t", 1)
                _, kind, blob = meta.decode().split()
                if kind == "blob":
                    self.blobs[name.decode()] = blob
        self.pins = {}
        for name, pin in prior_freeze["inputs"].items():
            if sha(self.read(name)) != pin["sha256"]:
                raise ValueError(f"prior data binding changed: {name}")
        for name in sorted(self.blobs):
            if name.endswith(".py"):
                self.read(name)
        self.read("configs/ours_base.yaml")
        self.registry = {
            row["case_id"]: row for row in self.jsonl(DATA + "registry.jsonl")
        }
        for row in self.selected:
            self.read(DATA + self.registry[row["case_id"]]["paths"]["session"])

    def read(self, name):
        path = self.repo / name
        if not path.resolve().is_relative_to(self.repo.resolve()):
            raise ValueError(f"source path escaped: {name}")
        raw = path.read_bytes()
        blob = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
        if blob != self.blobs.get(name):
            raise ValueError(f"upstream source changed from pinned revision: {name}")
        self.pins[name] = {"sha256": sha(raw), "git_blob": blob, "bytes": len(raw)}
        return raw

    def jsonl(self, name):
        return [
            json.loads(line) for line in self.read(name).splitlines() if line.strip()
        ]

    def recheck(self):
        for name, pin in self.pins.items():
            if sha((self.repo / name).read_bytes()) != pin["sha256"]:
                raise ValueError(f"source changed during trace: {name}")

    def binding(self):
        here = Path(__file__).resolve().parent
        return {
            "source_revision": REVISION,
            "source_pins": self.pins,
            "prior_manifest_sha256": sha((self.prior / "MANIFEST.json").read_bytes()),
            "selected_case_ids": [row["case_id"] for row in self.selected],
            "implementation": {
                name: sha((here / name).read_bytes())
                for name in ("trace.py", "PROTOCOL.md")
            },
        }


class OfflineBoundary:
    """Fail before any optional provider, embedding, YAML-loader or socket use."""

    def __init__(self):
        self.attempts = Counter()

    def forbidden(self, kind):
        def reject(*args, **kwargs):
            self.attempts[kind] += 1
            raise RuntimeError(f"offline diagnostic forbids {kind}")

        return reject

    def audit(self, event, args):
        if event.startswith("socket.") and event not in {"socket.__new__"}:
            self.forbidden("network")()

    def install(self, repo):
        sys.addaudithook(self.audit)
        yaml = types.ModuleType("yaml")
        yaml.safe_load = self.forbidden("yaml_loader")
        sys.modules["yaml"] = yaml
        openai = types.ModuleType("openai")
        openai.OpenAI = self.forbidden("provider_constructor")
        sys.modules["openai"] = openai
        sys.path.insert(0, str(repo))
        client = importlib.import_module("client.model_client")
        client.run_llm = self.forbidden("model")
        client.run_embedding = self.forbidden("embedding")
        # Import agents after replacing both boundaries, so their imported aliases
        # are also fail-closed. All dataclasses and state logic remain original.
        self.driver = importlib.import_module("methods.ours.run_ours")
        self.executor = importlib.import_module("methods.ours.rollback_executor")
        self.contexts = importlib.import_module("methods.ours.selective_replay")
        self.support = importlib.import_module("methods.ours.support_checker")
        self.agent = importlib.import_module("agent.react_agent")
        self.config = importlib.import_module("methods.ours.ours_config")


def validator_probe(executor, steps, memories):
    try:
        executor._validate_repaired_trace(
            steps,
            {},
            {},
            historical_step_ids={s["step_id"] for s in steps},
            replacement_step_ids=set(),
            repaired_memories=memories,
        )
        return {"accepted": True, "error": None}
    except ValueError as error:
        return {"accepted": False, "error": str(error)}


def plan_summary(plan):
    return {
        key: value
        for key, value in plan.items()
        if key.endswith("_ids") or key in {"task_id", "method"}
    }


def trace_case(evidence, offline, prior, config):
    row = evidence.registry[prior["case_id"]]
    paths, task = row["paths"], row["task_id"]
    driver, executor = offline.driver, offline.executor
    steps, memories, session, labels = driver._load_and_validate_case_records(
        str(evidence.repo / DATA / paths["faulty_memories"]),
        str(evidence.repo / DATA / paths["faulty_tracesteps"]),
        str(evidence.repo / DATA / paths["session"]),
        task,
        sorted(row["faulty_memory_ids"]),
    )
    graph = driver.build_dependency_graph(task, steps, memories, session)
    provenance = {
        mid: {
            "producing_step_id": driver.find_producing_step(graph, mid),
            "stale_window": driver.find_stale_window(graph, mid, steps),
            "ancestor_chain": driver.walk_ancestor_chain(graph, mid),
        }
        for mid in sorted(row["faulty_memory_ids"])
    }
    affected = driver.compute_affected_subgraph(
        graph, sorted(row["faulty_memory_ids"]), provenance, steps
    )
    tainted = driver._build_affected_nodes_with_source(
        affected, sorted(row["faulty_memory_ids"]), provenance
    )
    support = driver.build_support_report(
        graph,
        sorted(row["faulty_memory_ids"]),
        tainted,
        use_trust_score=config.support_check.use_trust_score,
        trust_threshold=config.support_check.trust_threshold,
    )
    plan = driver.build_rollback_plan(
        graph,
        task,
        sorted(row["faulty_memory_ids"]),
        affected,
        support,
        provenance,
        config.ablation,
    )
    refs = [
        {"step": s["step_id"], "memory": mid}
        for s in steps
        for mid in s["used_ids"]
        if mid.startswith("m_") and mid not in {m["memory_id"] for m in memories}
    ]
    if refs != prior["faulty"]["missing_used_memory_references"]:
        raise ValueError(f"source selection/reference mismatch: {task}")
    missing_ids = sorted({ref["memory"] for ref in refs})
    agent = offline.agent.ReactAgent({}, {"domain": row["domain"]})
    snapshot = executor.setup_replay_state(agent, graph, plan, steps, memories, session)
    planned_memory_ids = sorted(
        m["memory_id"] for m in snapshot["memories_as_of_cutoff"]
    )
    clean_steps = [
        s
        for s in evidence.jsonl(DATA + f"{row['domain']}/clean/clean_tracesteps.jsonl")
        if s["task_id"] == task
    ]
    clean_memories = [
        m
        for m in evidence.jsonl(DATA + f"{row['domain']}/clean/clean_memories.jsonl")
        if m["task_id"] == task
    ]
    clean_graph = driver.build_dependency_graph(
        task, clean_steps, clean_memories, session
    )
    prefix_receipts = []
    for sid in dict.fromkeys(ref["step"] for ref in refs):
        consumers = {ref["memory"] for ref in refs if ref["step"] == sid}
        sides = {}
        for side, selected_steps, selected_memories, selected_graph in (
            ("faulty", steps, memories, graph),
            ("clean_reference", clean_steps, clean_memories, clean_graph),
        ):
            position = next(
                i for i, s in enumerate(selected_steps) if s["step_id"] == sid
            )
            test_agent = offline.agent.ReactAgent({}, {"domain": row["domain"]})
            test_agent.task_id = task
            executor._reduce_agent_state(
                test_agent,
                selected_graph,
                {},
                selected_steps,
                selected_memories,
                session,
                0,
                position,
            )
            context = offline.contexts.build_replay_context(
                driver.ReplayRuntime.from_agent(test_agent),
                selected_graph,
                sid,
                session,
                {},
                {},
            )
            present = sorted(
                mid
                for mid in consumers
                if test_agent.memory_store.get_memory(mid) is not None
            )
            active = {m["memory_id"] for m in context.active_memories}
            sides[side] = {
                "prefix_length": position,
                "missing_ids_present_in_store": present,
                "missing_ids_in_context_active_memories": sorted(consumers & active),
                "store_memory_ids": sorted(
                    m["memory_id"] for m in test_agent.memory_store.get_memories()
                ),
                "context_active_memory_ids": sorted(active),
            }
        frontier = offline.support._collect_supporting_evidence(graph, sid)
        prefix_receipts.append(
            {
                "consumer_step": sid,
                "referenced_missing_ids": sorted(consumers),
                "diagnostic_not_planned_replay_state": True,
                "prefixes": sides,
                "remaining_direct_evidence_ids": sorted(frontier),
                "support_verdict_if_checked": offline.support.has_trusted_support(
                    graph,
                    sid,
                    set(tainted),
                    config.support_check.use_trust_score,
                    config.support_check.trust_threshold,
                ),
                "in_affected_set": sid in affected["affected_node_ids"],
                "in_support_report": sid in support["step_verdicts"],
                "plan_disposition": executor._disposition_for(
                    sid, executor._plan_step_sets(plan)
                ),
            }
        )
    return {
        "case_id": prior["case_id"],
        "task_id": task,
        "registry_fault_types": row["fault_types"],
        "loader_accepted": True,
        "loader_fault_types": labels,
        "missing_memory_ids": missing_ids,
        "missing_use_references": refs,
        "missing_invalidation_references": prior["faulty"][
            "missing_invalidated_memory_references"
        ],
        "missing_graph_nodes": [mid for mid in missing_ids if graph.node(mid) is None],
        "omitted_support_references": [
            ref
            for ref in refs
            if "support"
            not in graph.predecessor_edges(ref["step"]).get(ref["memory"], set())
        ],
        "graph_warnings": driver.validate_graph(graph),
        "plan": plan_summary(plan),
        "actual_planned_setup": {
            "first_replay_step_id": snapshot["first_replay_step_id"],
            "trace_prefix_length": snapshot["trace_prefix_length"],
            "memory_ids": planned_memory_ids,
            "unresolved_ids_present": sorted(
                set(missing_ids) & set(planned_memory_ids)
            ),
        },
        "unchanged_prefix_diagnostics": prefix_receipts,
        "unchanged_trace_validator_probe": validator_probe(executor, steps, memories),
        "clean_trace_validator_control": validator_probe(
            executor, clean_steps, clean_memories
        ),
    }


def symbols(evidence):
    selected = {
        "methods/ours/run_ours.py": {
            "_load_and_validate_case_records",
            "run",
            "run_dependency_graph",
            "_build_affected_nodes_with_source",
        },
        "methods/ours/build_dependency_graph.py": {
            "_add_edge",
            "_pass_memory_to_step_retrieval",
            "_pass_memory_consumption",
            "validate_graph",
        },
        "methods/ours/rollback_executor.py": {
            "_reduce_agent_state",
            "setup_replay_state",
            "_validate_repaired_trace",
            "replay_chain",
            "execute_rollback_plan",
        },
        "methods/ours/selective_replay.py": {"build_replay_context"},
        "methods/ours/support_checker.py": {
            "_collect_supporting_evidence",
            "has_trusted_support",
        },
    }
    result = {}
    for name, wanted in selected.items():
        tree = ast.parse(evidence.read(name))
        result[name] = {
            node.name: {"line": node.lineno, "end_line": node.end_lineno}
            for node in ast.walk(tree)
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
            and node.name in wanted
        }
        if result[name].keys() != wanted:
            raise ValueError(f"source symbol missing: {name}")
    return result


def controls(executor):
    step = {field: [] for field in executor._TRACE_LIST_FIELDS}
    step.update(step_id="s_001", step_type="claim", used_ids=["m_absent_control"])
    absent = validator_probe(executor, [step], [])
    bad_edge = dict(step, next_step_ids=["s_999"])
    dangling_step = validator_probe(executor, [bad_edge], [])
    if not absent["accepted"] or dangling_step["accepted"]:
        raise ValueError("validator contract controls changed from inspected source")
    return {
        "constructed_absent_memory_probe": absent,
        "constructed_dangling_step_probe": dangling_step,
        "these_are_not_released_cases": True,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--freeze-only", action="store_true")
    args = parser.parse_args()
    evidence = Evidence(args.source_root)
    source_symbols = symbols(evidence)
    binding = evidence.binding()
    if args.freeze_only:
        write_json(args.output, binding)
        return
    if binding != json.loads(Path(__file__).with_name("FREEZE.json").read_bytes()):
        raise ValueError("trace code or inputs differ from pre-execution freeze")
    args.output.mkdir(parents=True, exist_ok=False)
    write_json(args.output / "INPUTS.json", binding)
    write_json(args.output / "SYMBOLS.json", source_symbols)
    offline = OfflineBoundary()
    offline.install(evidence.repo)
    config = offline.config.OursConfig(
        offline.config.SupportCheckConfig(),
        offline.config.RollbackObjectiveConfig(),
        offline.config.AblationConfig(),
    )
    logging.basicConfig(level=logging.WARNING)
    write_json(
        args.output / "CONFIG.json",
        {
            "effective_original_dataclass_defaults": asdict(config),
            "agent_tools": [],
            "agent_config": {"domain": "shopping"},
            "yaml_loader_not_executed": True,
        },
    )
    contract_controls = controls(offline.executor)
    write_json(args.output / "CONTROLS.json", contract_controls)
    results = []
    for prior in evidence.selected:
        try:
            results.append(trace_case(evidence, offline, prior, config))
        except Exception as error:
            results.append(
                {
                    "case_id": prior["case_id"],
                    "error": f"{type(error).__name__}: {error}",
                }
            )
        write_json(args.output / f"case-{len(results):03}.json", results[-1])
    imports = {}
    for name, module in list(sys.modules.items()):
        filename = getattr(module, "__file__", None)
        if filename and Path(filename).resolve().is_relative_to(
            evidence.repo.resolve()
        ):
            relative = (
                Path(filename).resolve().relative_to(evidence.repo.resolve()).as_posix()
            )
            if relative not in evidence.pins:
                raise ValueError(f"unbound imported source: {relative}")
            imports[name] = relative
    evidence.recheck()
    valid = [row for row in results if "error" not in row]
    summary = {
        "selected_cases": len(evidence.selected),
        "processed_cases": len(results),
        "valid_cases": len(valid),
        "errors": [row for row in results if "error" in row],
        "loader_accepted_cases": sum(row["loader_accepted"] for row in valid),
        "missing_memory_case_identities": sum(
            len(row["missing_memory_ids"]) for row in valid
        ),
        "omitted_support_references": sum(
            len(row["omitted_support_references"]) for row in valid
        ),
        "unchanged_validator_accepted_cases": sum(
            row["unchanged_trace_validator_probe"]["accepted"] for row in valid
        ),
        "planned_setup_accepted_cases": len(valid),
        "diagnostic_consumer_cuts": sum(
            len(row["unchanged_prefix_diagnostics"]) for row in valid
        ),
        "guard_attempts": dict(offline.attempts),
        "new_model_calls": 0,
        "paid_compute": 0,
        "full_replay_executed": False,
        "source_unchanged": True,
        "python": sys.version,
        "imported_upstream_modules": imports,
    }
    summary["passed"] = len(valid) == len(results) == 6 and not offline.attempts
    write_json(args.output / "SUMMARY.json", summary)
    print(
        json.dumps(
            {
                key: value
                for key, value in summary.items()
                if key != "imported_upstream_modules"
            },
            indent=2,
        )
    )
    if not summary["passed"]:
        raise SystemExit("source trace blocked; partial receipts retained")


if __name__ == "__main__":
    main()
