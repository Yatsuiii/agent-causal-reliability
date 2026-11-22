"""Reproduce narrow parser coverage and independently check native record hashes."""

import ast
from datetime import datetime
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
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


def verify():
    freeze = read(HERE / "FREEZE.json")
    for path, want in freeze["pins"].items():
        assert digest(path) == want, path
    if (HERE / "MANIFEST.json").exists():
        for name, want in read(HERE / "MANIFEST.json").items():
            assert digest(HERE / name) == want
    assert read(HERE / "run-001/CLAIM.json") == {
        "state": "consumed",
        "freeze_sha256": digest(HERE / "FREEZE.json"),
    }
    rows = [
        json.loads(line)
        for line in (HERE / "run-001/CASES.jsonl").read_text().splitlines()
    ]
    assert [r["case_id"] for r in rows] == freeze["cases"] and len(rows) == 10
    registry = {
        r["case_id"]: r
        for r in map(json.loads, (DATA / "registry.jsonl").read_text().splitlines())
    }
    cache = {}

    def task_rows(path, task):
        if path not in cache:
            cache[path] = [
                json.loads(line) for line in (DATA / path).read_text().splitlines()
            ]
        return [r for r in cache[path] if r["task_id"] == task]

    spec = importlib.util.spec_from_file_location("frozen_intent", HERE / "intent.py")
    policy = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(policy)
    tree = ast.parse((REPO / "agent/memory_store.py").read_bytes())
    cls = next(
        n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "Memory"
    )
    fields = [n.target.id for n in cls.body if isinstance(n, ast.AnnAssign)]
    oracle = next(
        ast.literal_eval(n.value)
        for n in tree.body
        if isinstance(n, ast.Assign)
        and any(
            isinstance(t, ast.Name) and t.id == "ORACLE_METADATA_FIELDS"
            for t in n.targets
        )
    )
    repaired = 0
    abstained = 0
    reasons = {}
    for row in rows:
        reg = registry[row["case_id"]]
        task = reg["task_id"]
        memories = task_rows(reg["paths"]["faulty_memories"], task)
        session = task_rows(reg["paths"]["session"], task)[0]["session"]
        visible = sorted(
            [
                {"memory_id": m["memory_id"], "content": m["content"]}
                for m in memories
                if m["status"] == "active"
            ],
            key=lambda m: m["memory_id"],
        )
        assert (
            row["input_snapshot_sha256"] == version(memories)
            and row["phase_a_visible_sha256"] == version(visible)
            and row["user_prefix_sha256"] == version(session[:-1])
        )
        assert (
            not row["policy_received_final_query"]
            and not row["policy_received_fault_root_or_oracle_fields"]
        )
        assert row["before_read"] == policy.read_active(visible)
        decision = policy.decide(session[:-1], visible)
        if row["status"] == "ABSTAIN":
            assert (
                decision["status"] == "ABSTAIN"
                and row["reason"] == decision["reason"]
                and row["native_updates"] == 0
            )
            abstained += 1
            reasons[row["reason"]] = reasons.get(row["reason"], 0) + 1
            continue
        assert row["status"] == "REPAIRED" and decision["status"] == "UPDATE"
        repaired += 1
        selected = decision["memory_id"]
        new = row["new_memory_id"]
        goal = decision["goal"]["transition"]
        assert (
            selected == row["selected_memory_id"]
            and selected in reg["faulty_memory_ids"]
            and row["selected_is_planted_root"]
        )
        assert (
            goal == row["source_transition"]
            and row["source_user_turn_sha256"]
            == hashlib.sha256(session[goal["user_turn"] - 1].encode()).hexdigest()
        )
        assert (
            row["replacement_content_sha256"]
            == hashlib.sha256(decision["replacement_content"].encode()).hexdigest()
        )
        native_before = {}
        for record in memories:
            native = {name: record.get(name) for name in fields}
            for name in ("created_at", "last_modified_at"):
                native[name] = datetime.fromisoformat(native[name]).isoformat()
            native_before[native["memory_id"]] = native
        assert set(row["protected_record_hashes"]) == set(native_before) - {selected}
        for mid, want in row["protected_record_hashes"].items():
            assert version(native_before[mid]) == want
        retired = {**native_before[selected], "status": "superseded"}
        replacement = {
            **native_before[selected],
            "memory_id": new,
            "status": "active",
            "supersedes": selected,
            "content": decision["replacement_content"],
            "source": "user_input",
            "last_modified_by": f"user_input_{goal['user_turn']}",
            "derived_from": [],
            "fault_type": None,
            **{name: None for name in oracle},
        }
        del retired["last_modified_at"]
        del replacement["last_modified_at"]
        assert row["changed_record_hashes_excluding_last_modified_at"] == {
            selected: version(retired),
            new: version(replacement),
        }
        native_before[selected]["status"] = "superseded"
        native_before[new] = replacement
        after = sorted(
            [
                {"memory_id": mid, "content": m["content"]}
                for mid, m in native_before.items()
                if m["status"] == "active"
            ],
            key=lambda m: m["memory_id"],
        )
        assert row["phase_b_visible_sha256"] == version(after)
        assert (
            row["after_read"]
            == policy.read_active(after)
            == {"active_order_id": goal["to_order"], "evidence_memory_ids": [new]}
        )
        assert (
            row["native_roundtrip_exact"]
            and row["native_updates"] == 1
            and not row["phase_b_received_user_history_or_evaluator"]
        )
    result = read(HERE / "run-001/RESULTS.json")
    assert (
        repaired == 1
        and abstained == 9
        and result["statuses"] == {"REPAIRED": 1, "ABSTAIN": 9}
    )
    assert (
        result["native_updates"] == result["native_update_attempts"] == 1
        and result["non_target_records_exact_total"] == 4
    )
    assert (
        result["native_primary_store_instances"] == 10
        and result["native_reload_instances"] == 1
    )
    assert (
        result["model_calls"]
        == result["vocabulary_calls"]
        == result["embedding_provider_calls"]
        == result["unexpected_embedding_stub_calls"]
        == result["paid_compute"]
        == 0
    )
    assert "Ran 4 tests" in (HERE / "TESTS.txt").read_text() and (
        HERE / "TESTS.txt"
    ).read_text().rstrip().endswith("OK")
    return {
        "verified": True,
        "cases_checked": 10,
        "repaired": repaired,
        "abstained": abstained,
        "abstention_reasons": reasons,
        "protected_native_records_checked": 4,
        "model_calls": 0,
        "verification_native_updates": 0,
        "pins_checked": len(freeze["pins"]),
        "verdict": "Narrow parser is not an adequate whole-stale-family baseline; do not interpret scope gaps as causal difficulty",
    }


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2, sort_keys=True))
