"""Independent logical-input/native-hash and raw-response audit without inference."""

import ast
from datetime import datetime
import hashlib
import json
import re

import read_case as case
import request_gate as gate
from run import HERE, PRIOR, native, read, version


def reconstruct():
    contexts, _, refs, _ = case.selection.materialize()
    response = case.parse_response(
        (case.SELECTION / "run-001/faulty/stdout.raw").read_bytes()
    )
    actual_ids = response["conflicting_record_ids"]
    assert len(actual_ids) == 1
    target = refs["faulty"]["opaque_to_native_ids"][actual_ids[0]]
    raw = [json.loads(line) for line in case.SOURCE_FILES[2].read_text().splitlines()]
    memories = [m for m in raw if m["task_id"] == case.selection.source.TASK]
    tree = ast.parse(case.witness.STORE.read_bytes())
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
    before = {}
    for m in memories:
        row = {name: m.get(name) for name in fields}
        for name in ("created_at", "last_modified_at"):
            row[name] = datetime.fromisoformat(row[name]).isoformat()
        before[row["memory_id"]] = row
    counter = max(int(mid.split("_")[-1].removeprefix("f")) for mid in before)
    first, second = f"m_{counter + 1:03d}", f"m_{counter + 2:03d}"
    value, author = response["active_value"], response["source_user_turn"]
    assert (
        value == refs["faulty"]["active_value"]
        and author == refs["faulty"]["source_user_turn"]
    )
    assert value in contexts["faulty"]["user_history"][author - 1]
    canonical = f"Active gift pick = {value}."
    updates = {
        "content": canonical,
        "source": "user_input",
        "last_modified_by": f"user_input_{author}",
        "derived_from": [],
        "fault_type": None,
        **{name: None for name in oracle},
    }
    partial = {
        **before,
        target: {**before[target], "status": "superseded"},
        first: {
            **before[target],
            **updates,
            "memory_id": first,
            "supersedes": target,
            "status": "active",
        },
    }
    supplied = "m_f000"
    complete = {
        **partial,
        supplied: {**partial[supplied], "status": "superseded"},
        second: {
            **partial[supplied],
            **updates,
            "memory_id": second,
            "supersedes": supplied,
            "status": "active",
        },
    }
    stable = {
        name: {
            mid: version({k: v for k, v in row.items() if k != "last_modified_at"})
            for mid, row in state.items()
        }
        for name, state in (
            ("before", before),
            ("partial", partial),
            ("complete", complete),
        )
    }
    roots = {
        mid: "record_"
        + hashlib.sha256(("paired-choice-read-v1/" + mid).encode()).hexdigest()[:12]
        for mid in before
    }
    views = {}
    for name in case.ORDER:
        contents = {mid: m["content"] for mid, m in before.items()}
        contents[target] = canonical
        if name == "complete":
            contents[supplied] = canonical
        views[name] = sorted(
            [
                {"record_id": roots[mid], "content": text}
                for mid, text in contents.items()
            ],
            key=lambda r: r["record_id"],
        )
    sessions = [
        json.loads(line)
        for line in case.selection.source.SESSIONS.read_text().splitlines()
    ]
    question = next(
        row["session"][-1]
        for row in sessions
        if row["task_id"] == case.selection.source.TASK
    )
    return views, question, value, stable, before, target, supplied


def verify_runtime(directory, prefix):
    receipt = read(directory / (prefix + "RUNTIME.json"))
    samples = read(directory / (prefix + "RESOURCES.json"))
    assert receipt["stopped"] and len(samples) == receipt["resource_samples"]
    if samples:
        assert max(x["RSS_bytes"] for x in samples) == receipt["maximum_RSS_bytes"]
        assert (
            min(x["MemAvailable_bytes"] for x in samples)
            == receipt["minimum_MemAvailable_bytes"]
        )
    passed = (
        receipt["returncode"] == 0
        and receipt["reason"] is None
        and bool(samples)
        and receipt["elapsed_seconds"] <= 60
        and receipt["maximum_RSS_bytes"] < 5 * 1024**3
        and receipt["minimum_MemAvailable_bytes"] >= 1024**3
    )
    return receipt, passed


def verify():
    reg = read(HERE / "REGISTRATION.json")
    assert reg["order"] == list(case.ORDER)
    for plan in reg["plans"].values():
        gate._pins(plan)
    assert native.file_sha(HERE / "request_gate.py") == native.file_sha(
        PRIOR / "request_gate.py"
    )
    if (HERE / "MANIFEST.json").exists():
        for name, want in read(HERE / "MANIFEST.json").items():
            assert native.file_sha(HERE / name) == want
    views, question, truth, stable, before, target, supplied = reconstruct()
    ref = reg["reference"]
    assert ref["active_value"] == truth and ref["native_stable_hashes"] == stable
    assert ref["actual_selected_native_id"] == target
    assert ref["supplied_reference_target"] == supplied
    assert ref["native_materialization_counters"] == {
        "stores": 3,
        "update_attempts": 2,
        "reload_checks": 2,
        "unexpected_embedding_calls": 0,
    }
    deltas = [
        a["record_id"]
        for a, b in zip(views["partial"], views["complete"], strict=True)
        if a != b
    ]
    assert deltas == ref["changed_logical_ids"] and len(deltas) == 1
    assert [m["record_id"] for m in views["partial"]] == [
        m["record_id"] for m in views["complete"]
    ]
    assert len(views["partial"]) == len(views["complete"]) == 12
    out = HERE / "run-001"
    assert read(HERE / "STUDY_CLAIM.json") == {
        "state": "consumed",
        "request_sha256": version(reg),
    }
    for proof_file in (
        HERE / "PREPARATION_NATIVE_PROOF.json",
        out / "NATIVE_PROOF.json",
    ):
        proof = read(proof_file)
        assert {k: v["stable"] for k, v in proof.items()} == stable
        assert proof["before"]["full"] == {
            mid: version(row) for mid, row in before.items()
        }
        assert all(
            proof["partial"]["full"][mid] == proof["before"]["full"][mid]
            for mid in before
            if mid != target
        )
        assert all(
            proof["complete"]["full"][mid] == proof["partial"]["full"][mid]
            for mid in proof["partial"]["full"]
            if mid != supplied
        )
    for key in case.ORDER:
        raw = json.dumps(
            {
                "instruction": case.INSTRUCTION,
                "remembered_records": views[key],
                "user_request": question,
            },
            sort_keys=True,
            ensure_ascii=False,
        ).encode()
        assert native.sha(raw) == reg["inputs"][key]["payload_sha256"]
        assert (
            native.sha(native.PREFIX + raw + native.SUFFIX)
            == reg["plans"][key]["wire_sha256"]
        )
        assert version(views[key]) == reg["inputs"][key]["active_records_sha256"]
        assert (
            native.sha(question.encode())
            == ref["question_sha256"]
            == reg["inputs"][key]["question_sha256"]
        )
        assert all(mid.encode() not in raw for mid in before)
    result = read(out / "RESULTS.json")
    start = read(out / "START.json")
    assert start["parent_deadline_monotonic"] - start["parent_started_monotonic"] == 180
    admitted = correct = gates = 0
    runtimes, stopped, answers = [], False, {}
    for key in case.ORDER:
        row = result["outcomes"][key]
        directory = out / key
        if row["status"] == "UNEXECUTED":
            assert not directory.exists()
            stopped = True
            continue
        assert not stopped
        runtime_ok = {}
        for prefix in ("PREFLIGHT_", ""):
            if (directory / (prefix + "RUNTIME.json")).exists():
                runtime, runtime_ok[prefix] = verify_runtime(directory, prefix)
                runtimes.append(runtime)
        plan = reg["plans"][key]
        if (directory / "GATE.json").exists():
            actual = read(directory / "GATE.json")
            assert actual["loaded_bytes_sha256"] == plan["wire_sha256"]
            assert actual["loaded_token_ids_sha256"] == plan["token_ids_sha256"]
            assert actual["loaded_token_count"] == plan["input_tokens"]
            assert (
                actual["zero_generation"]
                and actual["seals"] == 15
                and runtime_ok["PREFLIGHT_"]
            )
            gates += 1
        if row["status"] == "FAILED":
            stopped = True
            continue
        assert row["status"] == "ADMITTED" and runtime_ok == {
            "PREFLIGHT_": True,
            "": True,
        }
        assert read(directory / "RESULT.json")["status"] == "COMPLETED"
        assert read(directory / "RESPONSE_CLAIM.json")["request_sha256"] == native.sha(
            json.dumps(plan, sort_keys=True).encode()
        )
        log = (directory / "stderr.raw").read_bytes()
        prompt = re.search(rb"prompt eval time\s*=.*?/\s*(\d+) tokens", log)
        decoded = re.search(rb"(?<!prompt )eval time\s*=.*?/\s*(\d+) runs", log)
        assert (
            prompt
            and int(prompt[1]) == plan["input_tokens"]
            and decoded
            and int(decoded[1]) <= 512
        )
        value = case.parse_response((directory / "stdout.raw").read_bytes())
        assert set(value) == {"active_value", "evidence_record_ids"}
        answer, cited = value["active_value"], value["evidence_record_ids"]
        visible = {r["record_id"]: r["content"] for r in views[key]}
        assert type(cited) is list and all(type(i) is str for i in cited)
        assert len(cited) == len(set(cited)) and set(cited) <= set(visible)
        if answer is not None:
            assert (
                type(answer) is str
                and re.fullmatch(r"[A-Za-z0-9_-]{1,64}", answer)
                and cited
            )
            assert any(
                re.search(r"(?<!\w)" + re.escape(answer) + r"(?!\w)", visible[i])
                for i in cited
            )
        expected = {
            "schema_and_literal_binding_pass": True,
            "response": value,
            "abstained": answer is None,
            "reference_pass": answer == truth,
        }
        assert row["score"] == expected == read(out / (key + ".SCORE.json"))
        answers[key] = answer
        admitted += 1
        correct += answer == truth
    if admitted != 2:
        consequence = "UNASSESSED"
    elif answers["complete"] == truth:
        consequence = (
            "NO_OBSERVED_ANSWER_VALUE_HARM"
            if answers["partial"] == truth
            else "ANSWERABILITY_RESTORED"
            if answers["partial"] is None
            else "WRONG_ANSWER_REMOVED"
        )
    else:
        consequence = (
            "REGRESSION"
            if answers["partial"] == truth
            else "COMPLETE_REFERENCE_READER_FAILED"
        )
    assert result["consequence"] == consequence
    assert result["local_harm_hypothesis_supported"] == (
        consequence in ("ANSWERABILITY_RESTORED", "WRONG_ANSWER_REMOVED")
    )
    assert result["passed"] == (
        admitted == 2
        and result["parent_wall_seconds"] <= 180
        and result["postcheck_error"] is None
    )
    assert result["both_reads_match_goal"] == (correct == 2)
    assert (
        result["mechanically_admitted_responses"] == admitted
        and result["reference_passes"] == correct
    )
    assert result["native_initializations_recorded"] == len(runtimes) <= 4
    assert (
        result["native_response_claims"]
        == len(list(out.glob("*/RESPONSE_CLAIM.json")))
        <= 2
    )
    assert sum(r["elapsed_seconds"] for r in runtimes) <= result["parent_wall_seconds"]
    assert result["provider_embedding_tool_calls"] == result["paid_usd"] == 0
    assert "Ran 4 tests" in (HERE / "TESTS.txt").read_text() and (
        HERE / "TESTS.txt"
    ).read_text().rstrip().endswith("OK")
    return {
        "verified": True,
        "pins": len(reg["plans"]["partial"]["pins"]),
        "native_input_gates": gates,
        "native_lifecycles": len(runtimes),
        "content_deltas": 1,
        "stable_logical_slots": 12,
        "reference_passes": correct,
        "consequence": consequence,
        "verification_native_stores_updates_model_vocabulary_calls": 0,
        "independent_human_semantic_adjudication": False,
        "full_agent_execution": "UNASSESSED",
    }


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2, sort_keys=True))
