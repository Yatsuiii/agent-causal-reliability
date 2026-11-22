"""Reconstruct native hashes and retained contradiction without writes/inference."""

import ast
from datetime import datetime
import hashlib
import json

from run import (
    HERE,
    PRIOR,
    READER,
    STORE,
    digest,
    load_module,
    pins_match,
    read,
    version,
)


def verify():
    freeze = read(HERE / "FREEZE.json")
    pins_match(freeze)
    if (HERE / "MANIFEST.json").exists():
        for name, want in read(HERE / "MANIFEST.json").items():
            assert digest(HERE / name) == want
    out = HERE / "run-001"
    assert read(out / "CLAIM.json") == {
        "state": "consumed",
        "freeze_sha256": digest(HERE / "FREEZE.json"),
    }
    result = read(out / "RESULTS.json")
    case = load_module("audited_selection_case", PRIOR / "selection_case.py")
    contexts, _, references, _ = case.materialize()
    proposal = case.parse_response((PRIOR / "run-001/faulty/stdout.raw").read_bytes())
    assert case.assess(proposal, contexts["faulty"], references) == read(
        PRIOR / "run-001/faulty.SCORE.json"
    )
    assert result["proposal_sha256"] == digest(PRIOR / "run-001/faulty/stdout.raw")
    ref = references["faulty"]
    assert len(proposal["conflicting_record_ids"]) == 1
    target = ref["opaque_to_native_ids"][proposal["conflicting_record_ids"][0]]
    assert target == result["selected_native_id"] == "m_f011"
    users = contexts["faulty"]["user_history"]
    value, turn = proposal["active_value"], proposal["source_user_turn"]
    assert value == result["active_value"] == ref["active_value"]
    assert turn == result["source_user_turn"] == ref["source_user_turn"]
    assert value in users[turn - 1]
    tree = ast.parse(STORE.read_bytes())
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
    raw = [json.loads(line) for line in case.SOURCE_FILES[2].read_text().splitlines()]
    records = [m for m in raw if m["task_id"] == case.source.TASK]
    assert (
        version(records)
        == result["input_snapshot_sha256"]
        == ref["input_snapshot_sha256"]
    )
    before = {}
    for record in records:
        native = {name: record.get(name) for name in fields}
        for name in ("created_at", "last_modified_at"):
            native[name] = datetime.fromisoformat(native[name]).isoformat()
        before[native["memory_id"]] = native
    protected = set(before) - {target}
    assert set(result["protected_full_record_hashes"]) == protected
    for mid in protected:
        assert version(before[mid]) == result["protected_full_record_hashes"][mid]
    counter = max(int(mid.split("_")[-1].removeprefix("f")) for mid in before)
    new_id = f"m_{counter + 1:03d}"
    assert new_id == result["replacement_id"]
    content = f"Active gift pick = {value}."
    assert (
        hashlib.sha256(content.encode()).hexdigest()
        == result["canonical_content_sha256"]
    )
    retired = {**before[target], "status": "superseded"}
    replacement = {
        **before[target],
        "memory_id": new_id,
        "status": "active",
        "supersedes": target,
        "content": content,
        "source": "user_input",
        "last_modified_by": f"user_input_{turn}",
        "derived_from": [],
        "fault_type": None,
        **{name: None for name in oracle},
    }
    del retired["last_modified_at"]
    del replacement["last_modified_at"]
    assert result["changed_record_hashes_excluding_last_modified_at"] == {
        target: version(retired),
        new_id: version(replacement),
    }
    after = {**before, target: retired, new_id: replacement}
    visible = sorted(
        [
            {"memory_id": mid, "content": m["content"]}
            for mid, m in after.items()
            if m["status"] == "active"
        ],
        key=lambda m: m["memory_id"],
    )
    assert version(visible) == result["phase_b_active_sha256"]
    reader = load_module("audited_one_fact_reader", READER)
    assert result["narrow_reader_answer"] == reader.read_active(visible)
    known_bad = set(ref["expected_native_ids"])
    remaining = sorted(mid for mid in known_bad if after[mid]["status"] == "active")
    assert remaining == ["m_f000"] == sorted(result["retained_contradictory_records"])
    for mid in remaining:
        receipt = result["retained_contradictory_records"][mid]
        assert receipt["full_record_sha256"] == version(before[mid])
        assert (
            receipt["content_sha256"]
            == hashlib.sha256(before[mid]["content"].encode()).hexdigest()
        )
        assert (
            receipt["content_and_status_exact"]
            and receipt["old_value_present"]
            and receipt["preference_directive_present"]
        )
        assert (
            "P0024" in before[mid]["content"]
            and "if there is any conflict" in before[mid]["content"]
        )
    assert result["protected_records_exact"] == len(protected) == 11
    assert result["non_conflicting_records_exact"] == len(set(before) - known_bad) == 10
    assert result["narrow_reader_matches_goal"] == (
        result["narrow_reader_answer"]["active_value"] == value
    )
    assert result["repair_complete"] == (not remaining)
    assert result["predicted_witness_observed"] == (
        result["narrow_reader_matches_goal"] and bool(remaining)
    )
    assert result["native_invariants_passed"] and result["native_roundtrip_exact"]
    assert (
        not result["writer_received_evaluator_labels"]
        and not result["phase_b_received_history_or_labels"]
    )
    assert result["counters"] == {
        "primary_stores": 1,
        "reloads": 1,
        "native_update_attempts": 1,
        "reader_calls": 1,
    }
    assert (
        result["unexpected_embedding_stub_calls"]
        == result["model_vocabulary_provider_embedding_domain_tool_calls"]
        == result["paid_usd"]
        == 0
    )
    assert "Ran 3 tests" in (HERE / "TESTS.txt").read_text()
    assert (HERE / "TESTS.txt").read_text().rstrip().endswith("OK")
    return {
        "verified": True,
        "pins": len(freeze["pins"]),
        "protected_native_records_checked": 11,
        "non_conflicting_records_checked": 10,
        "retained_contradictory_directives": 1,
        "narrow_read_matches_goal": result["narrow_reader_matches_goal"],
        "scoped_repair_complete": result["repair_complete"],
        "predicted_witness_observed": result["predicted_witness_observed"],
        "verification_native_stores_updates_model_calls": 0,
        "additional_pure_reader_calls": 1,
        "actual_agent_recurrence": "UNASSESSED",
    }


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2, sort_keys=True))
