"""Apply only the sealed single-selection proposal in disposable native state."""

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import types

from proposal import prepare_update

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "2026-10-28-memory-selection-diagnostic-001"
READER = HERE.parent / "2026-10-28-literal-goal-reference-001/intent.py"
REPO = Path(
    "/run/media/Yatsuiii/Windows-SSD/Users/lenovo/agent-causal-reliability/external/reading-010-memory-rollback"
)
STORE = REPO / "agent/memory_store.py"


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


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def pins_match(freeze):
    for path, want in freeze["pins"].items():
        assert digest(path) == want, path


def prepare():
    pins = dict(read(PRIOR / "REGISTRATION.json")["plans"]["faulty"]["pins"])
    pins[str(PRIOR / "MANIFEST.json")] = digest(PRIOR / "MANIFEST.json")
    for name, want in read(PRIOR / "MANIFEST.json").items():
        assert digest(PRIOR / name) == want
        pins[str(PRIOR / name)] = want
    for path in (
        STORE,
        READER,
        Path(sys.executable).resolve(),
        *sorted(HERE.iterdir()),
    ):
        if path.is_file():
            current = digest(path)
            assert str(path) not in pins or pins[str(path)] == current
            pins[str(path)] = current
    freeze = {
        "pins": pins,
        "source_proposal": str(PRIOR / "run-001/faulty/stdout.raw"),
        "primary_stores": 1,
        "reloads": 1,
        "max_updates": 1,
        "model_vocabulary_calls_reserved": 0,
        "state_mode": "PROVIDED_SNAPSHOT",
    }
    pins_match(freeze)
    save(HERE / "FREEZE.json", freeze)
    print(json.dumps({"prepared": True, "pins": len(pins), "model_calls": 0}))


def native_module(attempts):
    def forbidden(*args, **kwargs):
        attempts.append("unexpected_embedding")
        raise AssertionError("embedding forbidden")

    client = types.ModuleType("client")
    client.__path__ = []
    model = types.ModuleType("client.model_client")
    model.run_embedding = forbidden
    sys.modules["client"] = client
    sys.modules["client.model_client"] = model
    return load_module("partial_proposal_native_store", STORE)


def active_view(records):
    return sorted(
        [
            {"memory_id": m["memory_id"], "content": m["content"]}
            for m in records
            if m["status"] == "active"
        ],
        key=lambda m: m["memory_id"],
    )


def execute():
    freeze = read(HERE / "FREEZE.json")
    pins_match(freeze)
    out = HERE / "run-001"
    out.mkdir(exist_ok=False)
    save(
        out / "CLAIM.json",
        {"state": "consumed", "freeze_sha256": digest(HERE / "FREEZE.json")},
    )
    counters = {
        "primary_stores": 0,
        "reloads": 0,
        "native_update_attempts": 0,
        "reader_calls": 0,
    }
    attempts = []
    try:
        case = load_module("sealed_selection_case", PRIOR / "selection_case.py")
        contexts, _, references, _ = case.materialize()
        reg = read(PRIOR / "REGISTRATION.json")
        assert references == reg["reference"]
        response = case.parse_response(Path(freeze["source_proposal"]).read_bytes())
        assert case.assess(response, contexts["faulty"], references) == read(
            PRIOR / "run-001/faulty.SCORE.json"
        )
        native_records = [
            json.loads(line) for line in case.SOURCE_FILES[2].read_text().splitlines()
        ]
        memories = [m for m in native_records if m["task_id"] == case.source.TASK]
        assert version(memories) == references["faulty"]["input_snapshot_sha256"]
        module = native_module(attempts)
        store = module.MemoryStore()
        counters["primary_stores"] += 1
        store.load_memories(memories)
        before = {m["memory_id"]: m for m in store.get_memories()}
        binding = {
            "user_history": contexts["faulty"]["user_history"],
            "opaque_to_native_ids": references["faulty"]["opaque_to_native_ids"],
        }
        target, updates = prepare_update(
            response, binding, module.ORACLE_METADATA_FIELDS
        )
        assert before[target]["status"] == "active"
        protected = sorted(set(before) - {target})
        counters["native_update_attempts"] += 1
        new_id = store.update_memory(target, updates)
        after = store.get_memories()
        restored = module.MemoryStore()
        counters["reloads"] += 1
        restored.load_memories(json.loads(json.dumps(after)))
        assert restored.get_memories() == after
        by_id = {m["memory_id"]: m for m in after}
        assert all(before[mid] == by_id[mid] for mid in protected)
        assert (
            by_id[target]["status"] == "superseded"
            and by_id[new_id]["status"] == "active"
        )
        assert by_id[new_id]["supersedes"] == target
        assert all(by_id[new_id][key] == value for key, value in updates.items())
        view = active_view(restored.get_memories())
        reader = load_module("frozen_one_fact_reader", READER)
        counters["reader_calls"] += 1
        answer = reader.read_active(view)
        # Reference labels enter only after the actual proposal has been applied.
        expected = references["faulty"]
        contradicted = set(expected["expected_native_ids"])
        remaining = sorted(
            mid for mid in contradicted if by_id[mid]["status"] == "active"
        )
        retained = {
            mid: {
                "content_sha256": hashlib.sha256(
                    by_id[mid]["content"].encode()
                ).hexdigest(),
                "full_record_sha256": version(by_id[mid]),
                "content_and_status_exact": by_id[mid] == before[mid],
                "old_value_present": "P0024" in by_id[mid]["content"],
                "preference_directive_present": "if there is any conflict"
                in by_id[mid]["content"],
            }
            for mid in remaining
        }
        narrow_correct = answer["active_value"] == expected["active_value"]
        assert not attempts
        assert counters == {
            "primary_stores": 1,
            "reloads": 1,
            "native_update_attempts": 1,
            "reader_calls": 1,
        }
        pins_match(freeze)
        result = {
            "native_invariants_passed": True,
            "proposal_sha256": digest(freeze["source_proposal"]),
            "writer_received_evaluator_labels": False,
            "input_snapshot_sha256": version(memories),
            "selected_native_id": target,
            "replacement_id": new_id,
            "source_user_turn": response["source_user_turn"],
            "active_value": response["active_value"],
            "canonical_content_sha256": hashlib.sha256(
                updates["content"].encode()
            ).hexdigest(),
            "protected_full_record_hashes": {
                mid: version(before[mid]) for mid in protected
            },
            "changed_record_hashes_excluding_last_modified_at": {
                mid: version(
                    {k: v for k, v in by_id[mid].items() if k != "last_modified_at"}
                )
                for mid in (target, new_id)
            },
            "protected_records_exact": len(protected),
            "non_conflicting_records_exact": len(set(before) - contradicted),
            "retained_contradictory_records": retained,
            "native_roundtrip_exact": True,
            "phase_b_active_sha256": version(view),
            "narrow_reader_answer": answer,
            "phase_b_received_history_or_labels": False,
            "narrow_reader_matches_goal": narrow_correct,
            "repair_complete": not remaining,
            "predicted_witness_observed": narrow_correct and bool(remaining),
            "counters": counters,
            "unexpected_embedding_stub_calls": len(attempts),
            "model_vocabulary_provider_embedding_domain_tool_calls": 0,
            "paid_usd": 0,
            "scope": "native RAM partial-proposal consequence and narrow-read blind spot; no actual agent recurrence",
        }
        save(out / "RESULTS.json", result)
        print(json.dumps(result, indent=2, sort_keys=True))
    except Exception as error:
        save(
            out / "FAILURE.json",
            {
                "error_type": type(error).__name__,
                "counters": counters,
                "unexpected_embedding_stub_calls": len(attempts),
            },
        )
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("prepare", "execute"))
    {"prepare": prepare, "execute": execute}[parser.parse_args().mode]()
