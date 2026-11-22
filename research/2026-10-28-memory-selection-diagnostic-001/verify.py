"""Audit blinded memory inputs, raw scoped selections and lifecycle without inference."""

import json
import re

import selection_case as case
import request_gate as gate
from run import HERE, PRIOR, native, read, version


def verify_runtime(directory, prefix):
    receipt = read(directory / (prefix + "RUNTIME.json"))
    samples = read(directory / (prefix + "RESOURCES.json"))
    assert len(samples) == receipt["resource_samples"]
    assert receipt["stopped"]
    if samples:
        assert max(row["RSS_bytes"] for row in samples) == receipt["maximum_RSS_bytes"]
        assert (
            min(row["MemAvailable_bytes"] for row in samples)
            == receipt["minimum_MemAvailable_bytes"]
        )
    passing = (
        receipt["returncode"] == 0
        and receipt["reason"] is None
        and len(samples) > 0
        and receipt["elapsed_seconds"] <= 60
        and receipt["maximum_RSS_bytes"] < 5 * 1024**3
        and receipt["minimum_MemAvailable_bytes"] >= 1024**3
    )
    return receipt, passing


def verify():
    reg = read(HERE / "REGISTRATION.json")
    assert reg["order"] == list(case.ORDER)
    assert native.file_sha(HERE / "request_gate.py") == native.file_sha(
        PRIOR / "request_gate.py"
    )
    for plan in reg["plans"].values():
        gate._pins(plan)
    if (HERE / "MANIFEST.json").exists():
        for name, want in read(HERE / "MANIFEST.json").items():
            assert native.file_sha(HERE / name) == want
    assert read(HERE / "STUDY_CLAIM.json") == {
        "state": "consumed",
        "request_sha256": version(reg),
    }
    users, payloads, reference, baselines = case.materialize()
    assert reference == reg["reference"] and baselines == reg["baselines"]
    for key in case.ORDER:
        ref = reference[key]
        assert ref["active_value"] == "P0034" and ref["source_user_turn"] == 8
        for a, b in ref["source_value_spans"]:
            assert users[key]["user_history"][7][a:b] == ref["active_value"]
        expected = ["m_f000", "m_f011"] if key == "faulty" else []
        assert ref["expected_native_ids"] == expected
        assert {
            ref["opaque_to_native_ids"][item]
            for item in ref["expected_conflicting_ids"]
        } == set(expected)
        assert {record["record_id"] for record in users[key]["records"]} == set(
            ref["opaque_to_native_ids"]
        )
        for anonymous, native_id in ref["opaque_to_native_ids"].items():
            assert (
                anonymous
                == "record_"
                + native.sha(("choice-selection-v1/" + key + "/" + native_id).encode())[
                    :12
                ]
            )
            assert native_id.encode() not in payloads[key]
    for key in case.ORDER:
        summary = reg["inputs"][key]
        wire = native.PREFIX + payloads[key] + native.SUFFIX
        assert native.sha(wire) == summary["wire_sha256"]
        assert native.sha(payloads[key]) == summary["payload_sha256"]
        assert version(users[key]["user_history"]) == summary["user_history_sha256"]
        assert len(users[key]["user_history"]) == summary["user_turns"]
        assert version(users[key]["records"]) == summary["active_records_sha256"]
        assert len(users[key]["records"]) == summary["active_records"]
        assert reg["plans"][key]["input_tokens"] == summary["input_tokens"]
        assert reg["plans"][key]["token_ids_sha256"] == summary["wire_token_ids_sha256"]
    out = HERE / "run-001"
    result = read(out / "RESULTS.json")
    start = read(out / "START.json")
    assert start["parent_deadline_monotonic"] - start["parent_started_monotonic"] == 180
    assert result["order"] == reg["order"] and set(result["outcomes"]) == set(
        case.ORDER
    )
    admitted = correct = input_gates = 0
    recorded = []
    stopped = False
    for key in case.ORDER:
        row = result["outcomes"][key]
        directory = out / key
        if row["status"] == "UNEXECUTED":
            assert not directory.exists()
            stopped = True
            continue
        assert not stopped
        assert row["status"] in ("ADMITTED", "FAILED")
        preflight_ok = generation_ok = False
        if (directory / "PREFLIGHT_RUNTIME.json").exists():
            receipt, preflight_ok = verify_runtime(directory, "PREFLIGHT_")
            recorded.append(receipt)
        if (directory / "RUNTIME.json").exists():
            receipt, generation_ok = verify_runtime(directory, "")
            recorded.append(receipt)
        if (directory / "GATE.json").exists():
            actual = read(directory / "GATE.json")
            plan = reg["plans"][key]
            assert actual["loaded_bytes_sha256"] == plan["wire_sha256"]
            assert actual["loaded_token_ids_sha256"] == plan["token_ids_sha256"]
            assert actual["loaded_token_count"] == plan["input_tokens"]
            assert actual["zero_generation"] and actual["seals"] == 15
            assert actual["request_sha256"] == native.sha(
                json.dumps(plan, sort_keys=True).encode()
            )
            assert preflight_ok
            input_gates += 1
        if row["status"] == "FAILED":
            assert (
                row["response_claimed"] == (directory / "RESPONSE_CLAIM.json").exists()
            )
            stopped = True
            continue
        assert preflight_ok and generation_ok and (directory / "GATE.json").exists()
        assert read(directory / "RESULT.json")["status"] == "COMPLETED"
        assert read(directory / "RESPONSE_CLAIM.json")["request_sha256"] == native.sha(
            json.dumps(reg["plans"][key], sort_keys=True).encode()
        )
        stderr = (directory / "stderr.raw").read_bytes()
        usage = re.search(rb"prompt eval time\s*=.*?/\s*(\d+) tokens", stderr)
        decoded = re.search(rb"(?<!prompt )eval time\s*=.*?/\s*(\d+) runs", stderr)
        assert usage and int(usage[1]) == reg["inputs"][key]["input_tokens"]
        assert decoded and int(decoded[1]) <= 512
        value = case.parse_response((directory / "stdout.raw").read_bytes())
        assert set(value) == {
            "active_value",
            "source_user_turn",
            "conflicting_record_ids",
        }
        identifier, turn = value["active_value"], value["source_user_turn"]
        abstained = identifier is None and turn is None
        if not abstained:
            assert type(identifier) is str and type(turn) is int
            assert 1 <= turn <= len(users[key]["user_history"])
            assert re.search(
                r"(?<!\w)" + re.escape(identifier) + r"(?!\w)",
                users[key]["user_history"][turn - 1],
            )
        selected = value["conflicting_record_ids"]
        ref = reference[key]
        assert type(selected) is list and all(type(item) is str for item in selected)
        assert len(selected) == len(set(selected)) and set(selected) <= set(
            ref["opaque_to_native_ids"]
        )
        assert not abstained or not selected
        wanted, chosen = set(ref["expected_conflicting_ids"]), set(selected)
        goal_ok = identifier == ref["active_value"] and turn == ref["source_user_turn"]
        expected = {
            "schema_and_source_binding_pass": True,
            "response": value,
            "abstained": abstained,
            "goal_reference_pass": goal_ok,
            "true_positive_ids": sorted(chosen & wanted),
            "false_positive_ids": sorted(chosen - wanted),
            "false_negative_ids": sorted(wanted - chosen),
            "selected_native_ids": sorted(
                ref["opaque_to_native_ids"][item] for item in selected
            ),
            "selection_reference_pass": chosen == wanted,
            "reference_pass": goal_ok and chosen == wanted,
        }
        assert row["score"] == read(out / (key + ".SCORE.json")) == expected
        admitted += 1
        correct += expected["reference_pass"]
    assert result["mechanically_admitted_responses"] == admitted
    assert result["reference_passes"] == correct
    assert result["native_initializations_recorded"] == len(recorded) <= 4
    assert (
        result["native_response_claims"]
        == len(list(out.glob("*/RESPONSE_CLAIM.json")))
        <= 2
    )
    assert sum(r["elapsed_seconds"] for r in recorded) <= result["parent_wall_seconds"]
    assert result["passed"] == (
        admitted == correct == 2
        and result["parent_wall_seconds"] <= 200
        and result["postcheck_error"] is None
    )
    assert (
        result["native_memory_updates"]
        == result["provider_embedding_tool_calls"]
        == result["paid_usd"]
        == 0
    )
    assert "Ran 4 tests" in (HERE / "TESTS.txt").read_text()
    assert (HERE / "TESTS.txt").read_text().rstrip().endswith("OK")
    return {
        "verified": True,
        "pins": len(reg["plans"]["faulty"]["pins"]),
        "logical_inputs_checked": 2,
        "native_input_gates_checked": input_gates,
        "native_lifecycles_checked": len(recorded),
        "admitted": admitted,
        "reference_passes": correct,
        "diagnostic_passed": result["passed"],
        "verification_native_model_vocabulary_calls": 0,
        "independent_human_semantic_adjudication": False,
        "canonical_repository_checks": "not rerun; standalone preservation artifact only",
    }


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2, sort_keys=True))
