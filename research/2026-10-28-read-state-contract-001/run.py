"""Forty explicit read-state comparisons and a paired native retrieval fixture."""

import argparse
from collections import Counter, defaultdict
from copy import deepcopy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import types

from read_visibility import check_read

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "2026-10-28-reconcile-reach-001"
REPO = Path(
    "/run/media/Yatsuiii/Windows-SSD/Users/lenovo/agent-causal-reliability/external/reading-010-memory-rollback"
)
DATA = REPO / "data/controlled_benchmark"
MODES = ("TRACE_PREFIX", "PROVIDED_SNAPSHOT")


def read(path):
    return json.loads(Path(path).read_bytes())


def digest(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def save(path, value):
    with Path(path).open("x") as stream:
        json.dump(value, stream, indent=2, sort_keys=True)
        stream.write("\n")


def version(value):
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, ensure_ascii=False).encode()
    ).hexdigest()


def check_pins(freeze):
    for name, want in freeze["pins"].items():
        assert digest(name) == want, name


def prepare():
    pins = dict(read(PRIOR / "FREEZE.json")["pins"])
    pins[str(PRIOR / "MANIFEST.json")] = digest(PRIOR / "MANIFEST.json")
    for name, want in read(PRIOR / "MANIFEST.json").items():
        assert digest(PRIOR / name) == want
        pins[str(PRIOR / name)] = want
    for name in ("run.py", "read_visibility.py", "test_visibility.py", "PROTOCOL.md"):
        pins[str(HERE / name)] = digest(HERE / name)
    pins[str(Path(sys.executable).resolve())] = digest(Path(sys.executable).resolve())
    freeze = {
        "cases": read(PRIOR / "FREEZE.json")["cases"],
        "pins": pins,
        "planned_cases": 40,
        "modes": MODES,
        "native_fixture_task": "customer_support_task_019",
        "native_retrieval_calls_reserved": 2,
        "local_embedding_failure_stubs_reserved": 2,
        "provider_model_embedding_calls_reserved": 0,
    }
    check_pins(freeze)
    save(HERE / "FREEZE.json", freeze)
    print(
        json.dumps(
            {
                "prepared": True,
                "cases": 40,
                "native_retrieval_calls": 2,
                "model_calls": 0,
                "pins": len(pins),
            }
        )
    )


def prefix_records(steps, memories, index):
    all_produced = {mid for s in steps for mid in s["generated_memory_ids"]}
    assert not set(m["memory_id"] for m in memories) - all_produced, (
        "fixture initial state unresolved"
    )
    table = {m["memory_id"]: m for m in memories}
    state = {}
    for step in steps[:index]:
        for mid in step["generated_memory_ids"]:
            state[mid] = {**table[mid], "status": "active"}
        if step["step_type"] in (
            "memory_update",
            "memory_consolidate",
            "memory_delete",
        ):
            for mid in step["invalidated_memory_ids"]:
                if mid in state:
                    state[mid]["status"] = (
                        "deleted"
                        if step["step_type"] == "memory_delete"
                        else "superseded"
                    )
    return list(state.values())


def native_fixture(steps, memories, session, index):
    calls = []

    def local_embedding_failure(*args, **kwargs):
        calls.append("local_fixture_failure")
        raise RuntimeError("local fixture: no embedding provider")

    client = types.ModuleType("client")
    client.__path__ = []
    model = types.ModuleType("client.model_client")
    model.run_embedding = local_embedding_failure
    sys.modules["client"] = client
    sys.modules["client.model_client"] = model
    name = "pinned_native_store_fixture"
    spec = importlib.util.spec_from_file_location(name, REPO / "agent/memory_store.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    inputs = {
        "TRACE_PREFIX": prefix_records(steps, memories, index),
        "PROVIDED_SNAPSHOT": deepcopy(memories),
    }
    result = {}
    recorded = sorted(steps[index]["used_ids"])
    for mode, records in inputs.items():
        store = module.MemoryStore()
        store.load_memories(records)
        returned = store.find_relevant_memories(
            session[-1], limit=10, task_id="customer_support_task_019"
        )
        ids = sorted(m.memory_id for m in returned)
        assert all(m.status == "active" for m in returned)
        expected = sorted(m["memory_id"] for m in records if m["status"] == "active")
        assert len(expected) <= 10 and ids == expected
        result[mode] = {
            "returned_ids": ids,
            "returned_count": len(ids),
            "all_returned_active": True,
            "recorded_read_ids": recorded,
            "matches_recorded_id_set": ids == recorded,
            "loaded_store_sha256": version(store.get_memories()),
            "query_sha256": hashlib.sha256(session[-1].encode()).hexdigest(),
        }
    assert len(calls) == 2
    assert "m_f002" not in result["TRACE_PREFIX"]["returned_ids"]
    assert "m_f002" in result["PROVIDED_SNAPSHOT"]["returned_ids"]
    assert (
        not result["TRACE_PREFIX"]["matches_recorded_id_set"]
        and result["PROVIDED_SNAPSHOT"]["matches_recorded_id_set"]
    )
    return {
        "task_id": "customer_support_task_019",
        "modes": result,
        "native_store_instances": 2,
        "native_retrieval_calls": 2,
        "local_embedding_failure_stubs": len(calls),
        "provider_embedding_calls": 0,
        "model_calls": 0,
        "native_repair_updates": 0,
        "scope": "active-pool/set conformance with local fallback; no original ranking/agent replay",
    }


def execute():
    freeze = read(HERE / "FREEZE.json")
    check_pins(freeze)
    output = HERE / "run-001"
    output.mkdir(exist_ok=False)
    save(
        output / "CLAIM.json",
        {"state": "consumed", "freeze_sha256": digest(HERE / "FREEZE.json")},
    )
    registry = {
        r["case_id"]: r
        for r in map(json.loads, (DATA / "registry.jsonl").read_text().splitlines())
    }
    cache = {}

    def task_rows(relative, task):
        if relative not in cache:
            cache[relative] = [
                json.loads(line) for line in (DATA / relative).read_text().splitlines()
            ]
        return [r for r in cache[relative] if r["task_id"] == task]

    rows = []
    fixture = None
    with (output / "CASES.jsonl").open("x") as stream:
        for cid in freeze["cases"]:
            reg = registry[cid]
            task = reg["task_id"]
            steps = task_rows(reg["paths"]["faulty_tracesteps"], task)
            memories = task_rows(reg["paths"]["faulty_memories"], task)
            session = task_rows(reg["paths"]["session"], task)[0]["session"]
            index = next(
                i
                for i, s in enumerate(steps)
                if s["user_input_id"] == f"user_input_{len(session)}"
            )
            assert steps[index]["step_type"] == "memory_read"
            views = {
                mode: check_read(steps, memories, index, state_mode=mode)
                for mode in MODES
            }
            differing = sorted(
                mid
                for mid in steps[index]["used_ids"]
                if views["TRACE_PREFIX"]["requested_dispositions"][mid]
                != views["PROVIDED_SNAPSHOT"]["requested_dispositions"][mid]
            )
            row = {
                "case_id": cid,
                "task_id": task,
                "fault_class": cid.split("/")[1],
                "read_step_id": steps[index]["step_id"],
                "views": views,
                "requested_state_disagreements": differing,
                "injection_marked_requested_ids": sorted(
                    m["memory_id"]
                    for m in memories
                    if m["memory_id"] in steps[index]["used_ids"]
                    and m.get("last_modified_by") == "injected_fault_script"
                ),
                "injection_activation_timing": "UNASSESSED",
                "input_memories_sha256": version(memories),
                "prefix_steps_sha256": version(steps[:index]),
            }
            rows.append(row)
            stream.write(json.dumps(row, sort_keys=True) + "\n")
            stream.flush()
            if task == freeze["native_fixture_task"]:
                fixture = native_fixture(steps, memories, session, index)
    assert fixture is not None
    check_pins(freeze)
    save(output / "NATIVE_FIXTURE.json", fixture)
    grouped = defaultdict(list)
    for row in rows:
        grouped[row["fault_class"]].append(row)

    def summary(group):
        return {
            "cases": len(group),
            "trace_prefix_statuses": dict(
                Counter(r["views"]["TRACE_PREFIX"]["status"] for r in group)
            ),
            "provided_snapshot_statuses": dict(
                Counter(r["views"]["PROVIDED_SNAPSHOT"]["status"] for r in group)
            ),
            "cases_with_requested_state_disagreement": sum(
                bool(r["requested_state_disagreements"]) for r in group
            ),
            "cases_with_snapshot_future_ids": sum(
                bool(r["views"]["PROVIDED_SNAPSHOT"]["snapshot_future_produced_ids"])
                for r in group
            ),
        }

    result = {
        "passed": len(rows) == 40,
        "summary": summary(rows),
        "by_class": {kind: summary(group) for kind, group in grouped.items()},
        "native_fixture_passed": True,
        "provider_model_embedding_calls": 0,
        "native_repair_updates": 0,
        "paid_compute": 0,
        "full_historical_replay": "UNASSESSED",
        "conclusion": "State initialization must be declared; snapshot consistency does not certify prefix replay",
    }
    save(output / "RESULTS.json", result)
    print(json.dumps(result, indent=2), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("prepare", "execute"))
    {"prepare": prepare, "execute": execute}[parser.parse_args().mode]()
