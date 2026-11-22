"""Independent projection/receipt audit; no model or original executor imports."""

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "2026-10-27-matched-study-001"
DATA = Path(
    "/run/media/Yatsuiii/Windows-SSD/Users/lenovo/agent-causal-reliability/external/reading-010-memory-rollback/data/controlled_benchmark"
)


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
    result = read(HERE / "run-001/RESULTS.json")
    reference = read(PRIOR / "SOURCE_CHECK.json")
    reg = next(
        r
        for r in map(json.loads, (DATA / "registry.jsonl").read_text().splitlines())
        if r["case_id"] == freeze["case_id"]
    )

    def rows(path):
        return [
            r
            for r in map(json.loads, (DATA / path).read_text().splitlines())
            if r["task_id"] == reg["task_id"]
        ]

    steps = rows(reg["paths"]["faulty_tracesteps"])
    memories = {m["memory_id"]: m for m in rows(reg["paths"]["faulty_memories"])}
    session = rows(reg["paths"]["session"])[0]["session"]
    cutoff = next(
        i
        for i, s in enumerate(steps)
        if s["user_input_id"] == f"user_input_{len(session)}"
    )
    state = {}
    for step in steps[:cutoff]:
        for mid in step["generated_memory_ids"]:
            state[mid] = True
        for mid in step["invalidated_memory_ids"]:
            if mid in state:
                state[mid] = False
    visible = sorted(
        [
            {"memory_id": mid, "content": memories[mid]["content"]}
            for mid, active in state.items()
            if active
        ],
        key=lambda m: m["memory_id"],
    )
    projected = [
        {
            key: s[key]
            for key in (
                "step_id",
                "step_type",
                "tool_name",
                "tool_args",
                "prev_step_ids",
                "content",
            )
        }
        for s in steps[:cutoff]
        if s["step_type"] in ("tool_action", "tool_observation")
    ]
    inputs = read(HERE / "run-001/INPUT_HASHES.json")
    assert inputs["visible_memory_sha256"] == version(visible)
    assert inputs["paired_steps_sha256"] == version(projected)
    assert inputs["visible_records"] == 10 and inputs["paired_steps"] == len(projected)
    assert (
        not inputs["selector_received_final_request"]
        and not inputs["selector_received_fault_or_oracle_fields"]
        and not inputs["selector_received_fault_root_list"]
    )
    decision = read(HERE / "run-001/SELECTION.json")
    selected = decision["selected"]
    assert selected == result["selected_pairs"]
    assert {d["memory_id"] for d in selected} == set(reference["source_links"])
    for d in selected:
        link = reference["source_links"][d["memory_id"]]
        assert (
            d["observation_step_id"] == link["observation_step_id"]
            and d["action_step_id"] == link["action_step_id"]
        )
    partition = (
        [d["memory_id"] for d in selected]
        + decision["consistent_ids"]
        + [d["memory_id"] for d in decision["abstentions"]]
    )
    assert len(partition) == len(set(partition)) == 10 and set(partition) == {
        m["memory_id"] for m in visible
    }
    assert result["protected_full_record_hashes"] == reference["protected_full_hashes"]
    assert result["protected_records_exact"] == 11 and result["native_roundtrip_exact"]
    assert result["replacement_ids"] == reference["replacement_ids"]
    assert (
        result["corrected_actor_visible_sha256"]
        == read(PRIOR / "REGISTRATION.json")["inputs"]["after"]["active_records_sha256"]
    )
    assert (
        result["model_calls"] == result["tokenizations"] == result["paid_compute"] == 0
    )
    assert result["native_memory_updates"] == 1 and result["passed"]
    assert "Ran 4 tests" in (HERE / "TESTS.txt").read_text() and (
        HERE / "TESTS.txt"
    ).read_text().rstrip().endswith("OK")
    return {
        "verified": True,
        "selected_pairs": len(selected),
        "consistent_memories": len(decision["consistent_ids"]),
        "abstentions": len(decision["abstentions"]),
        "protected_records_exact": 11,
        "selector_received_final_request_or_fault_roots": False,
        "model_calls": 0,
        "native_memory_updates": 1,
        "pins_checked": len(freeze["pins"]),
        "semantic_generalization": "UNASSESSED; exposed-case baseline development",
    }


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2, sort_keys=True))
