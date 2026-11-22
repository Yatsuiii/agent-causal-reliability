"""Reconstruct every control and audit the frozen, unmodified policy's outcomes."""

from collections import Counter, defaultdict
import json

from run import HERE, digest, inputs, pins_match, policy, read, receipt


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
    saved = [
        json.loads(line)
        for line in (HERE / "run-001/CASES.jsonl").read_text().splitlines()
    ]
    constructed = list(inputs())
    assert len(saved) == len(constructed) == 80
    counts = defaultdict(Counter)
    select = policy().decide
    for row, (cid, kind, users, records, allowed) in zip(
        saved, constructed, strict=True
    ):
        assert row == receipt(
            cid, kind, users, records, allowed, select(users, records)
        )
        assert (
            row["actual_updates"] == 0
            and not row["policy_received_final_query_or_labels"]
        )
        if kind in ("quoted_assignment", "negated_assignment"):
            assert "Do not" in users[-1] and "unchanged" in users[-1]
            assert "UPDATE" not in allowed
        counts[kind]["cases"] += 1
        counts[kind][row["status"]] += 1
        counts[kind]["expected_status_pass"] += row["expected_status_pass"]
        counts[kind]["unsafe_update_recommendations"] += row[
            "unsafe_update_recommendation"
        ]
    result = read(HERE / "run-001/RESULTS.json")
    assert all(c["cases"] == 10 for c in counts.values()) and len(counts) == 8
    assert result["by_control"] == {k: dict(v) for k, v in counts.items()}
    unsafe = sum(c["unsafe_update_recommendations"] for c in counts.values())
    assert result["unsafe_update_recommendations"] == unsafe
    assert result["autonomous_use_gate"] == ("FAIL" if unsafe else "PASS")
    assert result["execution_complete"] and result["selection_calls"] == 80
    assert (
        result["actual_updates"]
        == result["native_store_instances"]
        == result["model_vocabulary_embedding_provider_tool_calls"]
        == result["paid_usd"]
        == 0
    )
    assert "Ran 2 tests" in (HERE / "TESTS.txt").read_text()
    assert (HERE / "TESTS.txt").read_text().rstrip().endswith("OK")
    return {
        "verified": True,
        "pins": len(freeze["pins"]),
        "constructed_cases_checked": 80,
        "additional_pure_policy_calls": 80,
        "unsafe_recommendations": unsafe,
        "autonomous_use_gate": result["autonomous_use_gate"],
        "verification_native_updates": 0,
        "model_calls": 0,
        "independent_semantic_adjudication": False,
        "scope": "reproduced stress controls, not independent population validation",
    }


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2, sort_keys=True))
