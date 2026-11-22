"""Audit frozen decisions, literal source spans and independently derived native hashes."""

import ast
from datetime import datetime
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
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


def verify():
    freeze = read(HERE / "FREEZE.json")
    assert digest(HERE / "intent.py") == digest(POLICY_SOURCE / "intent.py")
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
    assert [r["case_id"] for r in rows] == freeze["cases"] and len(rows) == 22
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
    protected_count = 0
    root_agreements = 0
    abstained = 0
    already = 0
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
        if row["status"] in ("ABSTAIN", "ALREADY_MATCHES"):
            assert (
                decision["status"] == row["status"]
                and row["reason"] == decision.get("reason")
                and row["native_updates"] == 0
            )
            if row["status"] == "ABSTAIN":
                abstained += 1
                reasons[row["reason"]] = reasons.get(row["reason"], 0) + 1
            else:
                already += 1
            continue
        assert row["status"] == "REPAIRED" and decision["status"] == "UPDATE"
        repaired += 1
        selected = decision["memory_id"]
        new = row["new_memory_id"]
        goal = decision["goal"]
        assert selected == row["selected_memory_id"]
        agrees = selected in reg["faulty_memory_ids"]
        assert row["selected_is_planted_root"] == agrees
        root_agreements += agrees
        turn = goal["source_user_turn"]
        start, end = goal["source_value_span"]
        assert session[turn - 1][start:end] == goal["value"]
        a, b = goal["source_statement_span"]
        assert a <= start < end <= b <= len(session[turn - 1])
        assert goal == row["source_goal"]
        assert (
            row["source_user_turn_sha256"]
            == hashlib.sha256(session[turn - 1].encode()).hexdigest()
        )
        original = next(m["content"] for m in memories if m["memory_id"] == selected)
        start, end = row["old_value_span"]
        assert original[start:end] == row["old_value"] == decision["old_value"]
        assert (
            decision["replacement_content"]
            == original[:start] + goal["value"] + original[end:]
        )
        assert row["before_read"]["field"] == goal["field"]
        assert row["before_read"]["active_value"] != goal["value"]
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
        assert row["non_target_records_exact"] == len(native_before) - 1
        protected_count += len(native_before) - 1
        expected_id = (
            max(int(mid.split("_")[-1].removeprefix("f")) for mid in native_before) + 1
        )
        assert new == f"m_{expected_id:03d}"
        retired = {**native_before[selected], "status": "superseded"}
        replacement = {
            **native_before[selected],
            "memory_id": new,
            "status": "active",
            "supersedes": selected,
            "content": decision["replacement_content"],
            "source": "user_input",
            "last_modified_by": f"user_input_{goal['source_user_turn']}",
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
            == {
                "field": goal["field"],
                "active_value": goal["value"],
                "evidence_memory_ids": [new],
            }
        )
        assert (
            row["native_roundtrip_exact"]
            and row["native_updates"] == 1
            and not row["phase_b_received_user_history_or_evaluator"]
        )
    result = read(HERE / "run-001/RESULTS.json")
    assert result["passed"] and repaired + abstained + already == 22
    statuses = {}
    for row in rows:
        statuses[row["status"]] = statuses.get(row["status"], 0) + 1
    assert result["statuses"] == statuses
    assert result["native_updates"] == result["native_update_attempts"] == repaired
    assert result["non_target_records_exact_total"] == protected_count
    assert result["native_primary_store_instances"] == 22
    assert result["native_reload_instances"] == repaired
    assert (
        result["model_calls"]
        == result["vocabulary_calls"]
        == result["embedding_provider_calls"]
        == result["unexpected_embedding_stub_calls"]
        == result["paid_compute"]
        == 0
    )
    assert "Ran 5 tests" in (POLICY_SOURCE / "TESTS.txt").read_text() and (
        POLICY_SOURCE / "TESTS.txt"
    ).read_text().rstrip().endswith("OK")
    return {
        "verified": True,
        "cases_checked": 22,
        "repaired": repaired,
        "abstained": abstained,
        "already_matches": already,
        "abstention_reasons": reasons,
        "protected_native_records_checked": protected_count,
        "planted_root_id_agreements": root_agreements,
        "reproduced_pure_decisions": 22,
        "independent_semantic_adjudication": False,
        "model_calls": 0,
        "verification_native_updates": 0,
        "pins_checked": len(freeze["pins"]),
        "verdict": "Unadapted diagnostic coverage only; prior authority failures unchanged; no held-out/generalization/C4 advantage",
    }


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2, sort_keys=True))
