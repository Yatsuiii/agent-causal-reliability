"""Reproduce all original-clean decisions and check independent source spans."""

import json

from run import HERE, assess, digest, inputs, pins_match, policy, read, summarize


def verify():
    freeze = read(HERE / "FREEZE.json")
    pins_match(freeze)
    if (HERE / "MANIFEST.json").exists():
        for name, want in read(HERE / "MANIFEST.json").items():
            assert digest(HERE / name) == want
    assert read(HERE / "run-001/CLAIM.json") == {
        "state": "consumed",
        "freeze_sha256": digest(HERE / "FREEZE.json"),
    }
    rows = list(
        map(json.loads, (HERE / "run-001/CASES.jsonl").read_text().splitlines())
    )
    original = list(inputs())
    assert len(rows) == len(original) == 10
    assert [r["case_id"] for r in rows] == freeze["cases"]
    module = policy()
    for row, args in zip(rows, original, strict=True):
        assert row == assess(*args, module)
        users = args[2]
        goal = row["source_goal"]
        assert goal["status"] == "SUPPORTED"
        a, b = goal["source_value_span"]
        assert users[goal["source_user_turn"] - 1][a:b] == goal["value"]
        if row["read"]["field"] is not None:
            ids = row["read"]["evidence_memory_ids"]
            assert ids and set(ids) <= {m["memory_id"] for m in args[3]}
        assert row["actual_updates"] == 0
        assert not row["policy_received_labels_final_query_or_oracles"]
    result = read(HERE / "run-001/RESULTS.json")
    assert result == summarize(rows)
    return {
        "verified": True,
        "pins": len(freeze["pins"]),
        "original_clean_cases": 10,
        "additional_selection_calls": 10,
        "additional_role_reads": 10,
        "update_recommendations": result["update_recommendations"],
        "matching_role_reads": result["matching_role_reads"],
        "verification_native_updates": 0,
        "model_calls": 0,
        "independent_semantic_adjudication": False,
    }


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2, sort_keys=True))
