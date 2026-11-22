"""Twenty-two unadapted cross-domain native literal-goal references, zero model calls."""

import argparse
from collections import Counter
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import types

from intent import decide, read_active

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "2026-10-28-original-clean-reference-001"
POLICY_SOURCE = HERE.parent / "2026-10-28-literal-goal-reference-001"
REPO = Path(
    "/run/media/Yatsuiii/Windows-SSD/Users/lenovo/agent-causal-reliability/external/reading-010-memory-rollback"
)
DATA = REPO / "data/controlled_benchmark"


def read(path):
    return json.loads(Path(path).read_bytes())


def digest(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def version(value):
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, ensure_ascii=False).encode()
    ).hexdigest()


def save(path, value):
    with Path(path).open("x") as f:
        json.dump(value, f, indent=2, sort_keys=True)
        f.write("\n")


def pins_match(freeze):
    for name, want in freeze["pins"].items():
        assert digest(name) == want, name


def prepare():
    registry = map(json.loads, (DATA / "registry.jsonl").read_text().splitlines())
    cases = [
        r["case_id"]
        for r in registry
        if r["domain"] != "customer_support" and "/stale/" in r["case_id"]
    ]
    assert len(cases) == 22
    assert digest(HERE / "intent.py") == digest(POLICY_SOURCE / "intent.py")
    pins = dict(read(PRIOR / "FREEZE.json")["pins"])
    registry = map(json.loads, (DATA / "registry.jsonl").read_text().splitlines())
    for reg in registry:
        if reg["case_id"] in cases:
            for relative in reg["paths"].values():
                source = DATA / relative
                want = digest(source)
                assert str(source) not in pins or pins[str(source)] == want
                pins[str(source)] = want
    pins[str(PRIOR / "MANIFEST.json")] = digest(PRIOR / "MANIFEST.json")
    for name, want in read(PRIOR / "MANIFEST.json").items():
        assert digest(PRIOR / name) == want
        pins[str(PRIOR / name)] = want
    for name in (
        "run.py",
        "intent.py",
        "verify.py",
        "PROTOCOL.md",
    ):
        pins[str(HERE / name)] = digest(HERE / name)
    pins[str(Path(sys.executable).resolve())] = digest(Path(sys.executable).resolve())
    freeze = {
        "cases": cases,
        "pins": pins,
        "state_mode": "PROVIDED_SNAPSHOT",
        "phase_b": "FRESH_DETERMINISTIC_READ",
        "planned_cases": 22,
        "max_native_updates": 22,
        "max_native_primary_stores": 22,
        "max_native_reload_stores": 22,
        "max_native_update_attempts": 22,
        "exposure": "support-developed frozen rule; cross-domain cases may have prior project exposure; no blind/held-out claim",
        "model_embedding_provider_calls_reserved": 0,
    }
    pins_match(freeze)
    save(HERE / "FREEZE.json", freeze)
    print(
        json.dumps({"prepared": True, "cases": 22, "model_calls": 0, "pins": len(pins)})
    )


def native_module(attempts):
    def forbidden(*args, **kwargs):
        attempts.append("unexpected_embedding_call")
        raise AssertionError("embedding forbidden")

    client = types.ModuleType("client")
    client.__path__ = []
    model = types.ModuleType("client.model_client")
    model.run_embedding = forbidden
    sys.modules["client"] = client
    sys.modules["client.model_client"] = model
    name = "intent_reference_native_store"
    spec = importlib.util.spec_from_file_location(name, REPO / "agent/memory_store.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def active_view(records):
    return sorted(
        [
            {"memory_id": m["memory_id"], "content": m["content"]}
            for m in records
            if m["status"] == "active"
        ],
        key=lambda m: m["memory_id"],
    )


def one_case(reg, memories, session, module, counters):
    store = module.MemoryStore()
    counters["primary"] += 1
    store.load_memories(memories)
    initial = store.get_memories()
    visible = active_view(initial)
    # Final user query is absent from both policy arguments.
    decision = decide(session[:-1], visible)
    common = {
        "case_id": reg["case_id"],
        "state_mode": "PROVIDED_SNAPSHOT",
        "policy_received_final_query": False,
        "policy_received_fault_root_or_oracle_fields": False,
        "input_snapshot_sha256": version(memories),
        "phase_a_visible_sha256": version(visible),
        "user_prefix_sha256": version(session[:-1]),
        "before_read": read_active(visible),
    }
    if decision["status"] != "UPDATE":
        return {
            **common,
            "status": decision["status"],
            "reason": decision.get("reason"),
            "native_updates": 0,
        }
    selected = decision["memory_id"]
    goal = decision["goal"]
    turn = goal["source_user_turn"]
    start, end = goal["source_value_span"]
    assert session[turn - 1][start:end] == goal["value"]
    assert common["before_read"]["field"] == goal["field"]
    assert common["before_read"]["active_value"] != goal["value"]
    old = {m["memory_id"]: m for m in initial}
    start, end = decision["old_value_span"]
    assert old[selected]["content"][start:end] == decision["old_value"]
    assert decision["replacement_content"] == (
        old[selected]["content"][:start]
        + goal["value"]
        + old[selected]["content"][end:]
    )
    protected = sorted(set(old) - {selected})
    updates = {
        "content": decision["replacement_content"],
        "source": "user_input",
        "last_modified_by": f"user_input_{turn}",
        "derived_from": [],
        "fault_type": None,
        **{name: None for name in module.ORACLE_METADATA_FIELDS},
    }
    counters["update_attempts"] += 1
    new_id = store.update_memory(selected, updates)
    after = store.get_memories()
    restored = module.MemoryStore()
    counters["reloads"] += 1
    restored.load_memories(json.loads(json.dumps(after)))
    assert restored.get_memories() == after
    new = {m["memory_id"]: m for m in after}
    assert all(old[mid] == new[mid] for mid in protected)
    assert (
        new[selected]["status"] == "superseded"
        and new[new_id]["status"] == "active"
        and new[new_id]["supersedes"] == selected
    )
    assert (
        new[new_id]["last_modified_by"] == f"user_input_{turn}"
        and new[new_id]["source"] == "user_input"
    )
    phase_b = active_view(restored.get_memories())
    answer = read_active(phase_b)
    assert answer == {
        "field": goal["field"],
        "active_value": goal["value"],
        "evidence_memory_ids": [new_id],
    }
    stable_changed = {
        mid: {
            key: value for key, value in new[mid].items() if key != "last_modified_at"
        }
        for mid in (selected, new_id)
    }
    return {
        **common,
        "status": "REPAIRED",
        "selected_memory_id": selected,
        "new_memory_id": new_id,
        "source_goal": goal,
        "old_value": decision["old_value"],
        "old_value_span": decision["old_value_span"],
        "source_user_turn_sha256": hashlib.sha256(
            session[turn - 1].encode()
        ).hexdigest(),
        "replacement_content_sha256": hashlib.sha256(
            decision["replacement_content"].encode()
        ).hexdigest(),
        "selected_is_planted_root": selected in reg["faulty_memory_ids"],
        "non_target_records_exact": len(protected),
        "protected_record_hashes": {mid: version(old[mid]) for mid in protected},
        "changed_record_hashes_excluding_last_modified_at": {
            mid: version(row) for mid, row in stable_changed.items()
        },
        "native_roundtrip_exact": True,
        "native_updates": 1,
        "after_read": answer,
        "phase_b_visible_sha256": version(phase_b),
        "phase_b_received_user_history_or_evaluator": False,
    }


def execute():
    freeze = read(HERE / "FREEZE.json")
    pins_match(freeze)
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
    cached = {}

    def rows(path, task):
        if path not in cached:
            cached[path] = [
                json.loads(line) for line in (DATA / path).read_text().splitlines()
            ]
        return [r for r in cached[path] if r["task_id"] == task]

    attempts = []
    counters = {"primary": 0, "reloads": 0, "update_attempts": 0}
    module = native_module(attempts)
    results = []
    stopped = False
    with (output / "CASES.jsonl").open("x") as stream:
        for cid in freeze["cases"]:
            if stopped:
                row = {
                    "case_id": cid,
                    "status": "UNEXECUTED_PRIOR_FAILURE",
                    "native_updates": 0,
                }
            else:
                reg = registry[cid]
                task = reg["task_id"]
                try:
                    memories = rows(reg["paths"]["faulty_memories"], task)
                    session = rows(reg["paths"]["session"], task)[0]["session"]
                    row = one_case(reg, memories, session, module, counters)
                except Exception as error:
                    row = {
                        "case_id": cid,
                        "status": "FAILED",
                        "error_type": type(error).__name__,
                    }
                    stopped = True
            results.append(row)
            stream.write(json.dumps(row, sort_keys=True) + "\n")
            stream.flush()
    assert not attempts
    pins_match(freeze)
    summary = {
        "passed": not stopped,
        "planned": 22,
        "statuses": dict(Counter(r["status"] for r in results)),
        "native_updates": sum(r.get("native_updates", 0) for r in results),
        "non_target_records_exact_total": sum(
            r.get("non_target_records_exact", 0) for r in results
        ),
        "native_primary_store_instances": counters["primary"],
        "native_reload_instances": counters["reloads"],
        "native_update_attempts": counters["update_attempts"],
        "model_calls": 0,
        "vocabulary_calls": 0,
        "embedding_provider_calls": 0,
        "unexpected_embedding_stub_calls": len(attempts),
        "paid_compute": 0,
        "scope": "unadapted cross-domain ordinary reference on provided snapshots; no model/held-out/C4 claim",
    }
    assert summary["native_updates"] <= 22
    assert (
        counters["primary"] <= 22
        and counters["reloads"] <= 22
        and counters["update_attempts"] <= 22
    )
    save(output / "RESULTS.json", summary)
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("prepare", "execute"))
    {"prepare": prepare, "execute": execute}[parser.parse_args().mode]()
