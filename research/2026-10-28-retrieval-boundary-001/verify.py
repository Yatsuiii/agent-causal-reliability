"""Recompute original-source ranks and hashes; no native stores or inference."""

from datetime import datetime
import json

import audit


def verify():
    reg = audit.read(audit.HERE / "REGISTRATION.json")
    audit.pins_match(reg)
    raw, target, updates, question = audit.source_case()
    states = audit.expected_states(raw, target, updates)
    result = audit.read(audit.HERE / "run-001/RESULTS.json")
    assert result["native_stable_hashes"] == {
        key: audit.stable(value) for key, value in states.items()
    }
    assert (
        result["native_stable_hashes"]
        == audit.read(audit.PRIOR / "REGISTRATION.json")["reference"][
            "native_stable_hashes"
        ]
    )
    expected_calls, retrievals = 0, 0
    assert len(result["slices"]) == 10
    assert [(s["branch"], s["mode"]) for s in result["slices"]] == [
        (branch, mode) for branch in reg["states"] for mode in reg["modes"]
    ]
    for part in result["slices"]:
        mode, records = part["mode"], states[part["branch"]]
        active = [
            m for m in records if m["status"] == "active" and m["task_id"] == audit.TASK
        ]
        # Deliberately do not call audit.ranked or any native retrieval function.
        ordering = sorted(
            active,
            key=lambda m: (
                int(mode == "canonical_first" and m["content"] == updates["content"]),
                datetime.fromisoformat(m["created_at"]),
            ),
            reverse=True,
        )
        if mode == "empty_filter":
            ordering = []
        ids = [m["memory_id"] for m in ordering[:10]]
        assert part["expected_ids"] == ids
        assert part["omitted_active_ids"] == [m["memory_id"] for m in ordering[10:]]
        assert part["retrieved_ids"] == [ids] * (1 if mode == "empty_filter" else 2)
        assert part["return_count"] == len(ids)
        assert part["active_records"] == len(active) == 12
        assert part["remaining_directive_exposed"] == ("m_f000" in ids)
        assert part["current_choice_ids_exposed"] == [
            mid for mid in ids if mid in ("m_012", "m_013")
        ]
        assert (
            part["all_ranks_match"]
            and part["call_pattern_match"]
            and part["state_unchanged"]
        )
        kinds = {
            "query_exception": ["query", "query"],
            "batch_exception": ["query", "batch", "query", "batch"],
            "tied_vectors": ["query", "batch", "query"],
            "canonical_first": ["query", "batch", "query"],
            "empty_filter": [],
        }[mode]
        assert [c["kind"] for c in part["fixture_calls"]] == kinds
        for call in part["fixture_calls"]:
            assert call["normalize"] is True
            texts = (
                question if call["kind"] == "query" else [m["content"] for m in active]
            )
            assert call["input_sha256"] == audit.version(texts)
            assert call["count"] == (1 if call["kind"] == "query" else 12)
        expected_calls += len(kinds)
        retrievals += len(part["retrieved_ids"])
    assert expected_calls == 24 and retrievals == 18
    assert result["counters"] == reg["source_state_budget"]
    assert (
        result["all_slices_conform"] and result["created_at_preserved_on_both_updates"]
    )
    assert (
        result["unexpected_embedding_calls"]
        == result["model_provider_domain_tool_calls"]
        == 0
    )
    assert result["paid_usd"] == 0
    fixtures = audit.read(audit.HERE / "FIXTURE_CHECKS.json")
    assert fixtures["success"] and fixtures["tests_run"] == 3
    assert fixtures["counters"] == {
        "stores": 3,
        "ram_updates": 1,
        "retrieval_calls": 7,
        "embedding_fixture_calls": 11,
    }
    for path, want in reg["lineage_archives"].items():
        assert audit.digest(path) == want
    manifest = audit.HERE / "MANIFEST.json"
    if manifest.exists():
        for name, want in audit.read(manifest).items():
            assert audit.digest(audit.HERE / name) == want
    return {
        "passed": True,
        "pins_verified": len(reg["pins"]),
        "slices_verified": 10,
        "returned_sequences_verified": 18,
        "prior_archives_verified": len(reg["lineage_archives"]),
        "new_native_stores_or_updates": 0,
        "new_model_provider_calls": 0,
    }


if __name__ == "__main__":
    value = verify()
    audit.save(audit.HERE / "VERIFY.json", value)
    print(json.dumps(value, sort_keys=True))
