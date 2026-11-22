"""Independent source/prefix/native-record recount; optional deterministic reruns."""

import argparse
import ast
from datetime import datetime
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def version(value):
    return sha(json.dumps(value, sort_keys=True, ensure_ascii=False).encode())


def verify(project, reproduce):
    here = Path(__file__).resolve().parent
    frozen = json.loads((here / "FREEZE.json").read_bytes())
    repo = project / "external/reading-010-memory-rollback"
    for name, expected in frozen["implementation"].items():
        assert sha((here / name).read_bytes()) == expected, name
    prior_names = {
        "audit": "2026-10-27-controlled-prefix-audit-001",
        "trace": "2026-10-27-replay-source-trace-001",
        "gate": "2026-10-27-memory-input-contract-001",
    }
    priors = {key: here.parent / name for key, name in prior_names.items()}
    for key, directory in priors.items():
        assert (
            sha((directory / "MANIFEST.json").read_bytes())
            == frozen["prior_manifests"][key]
        )
        for name, expected in json.loads(
            (directory / "MANIFEST.json").read_bytes()
        ).items():
            assert sha((directory / name).read_bytes()) == expected, name
    for name, pin in frozen["source_pins"].items():
        raw = (repo / name).read_bytes()
        assert sha(raw) == pin["sha256"], name
        original = subprocess.run(
            [
                "git",
                "--no-optional-locks",
                "-C",
                str(repo),
                "show",
                frozen["source_revision"] + ":" + name,
            ],
            check=True,
            capture_output=True,
        ).stdout
        assert original == raw, name
    for filename, names in (
        ("FOLLOWUP_FREEZE.json", ("post_failure.py", "FOLLOWUP_PROTOCOL.md")),
        (
            "NATIVE_REFERENCE_FREEZE.json",
            ("native_reference.py", "NATIVE_REFERENCE_PROTOCOL.md"),
        ),
    ):
        binding = json.loads((here / filename).read_bytes())
        assert binding["original_binding"] == frozen
        for name in names:
            assert sha((here / name).read_bytes()) == binding["implementation"][name], (
                name
            )
    old_binding = json.loads(
        (here / "archive/NATIVE_REFERENCE_FREEZE.pre_lint.json").read_bytes()
    )
    assert old_binding["implementation"]["native_reference.py"] == sha(
        (here / "archive/native_reference_pre_lint.py").read_bytes()
    )
    assert old_binding == json.loads(
        (here / "native-reference-001/INPUTS.json").read_bytes()
    )
    assert (here / "archive/native_reference_pre_lint.py").read_text().replace(
        "from copy import deepcopy\n", "", 1
    ) == (here / "native_reference.py").read_text()
    previous = [
        json.loads(line)
        for line in (priors["audit"] / "run-001/CASES.jsonl").read_text().splitlines()
    ]
    gate_rows = [
        json.loads(line)
        for line in (priors["gate"] / "run-001/CASES.jsonl").read_text().splitlines()
    ]
    closed = {
        r["case_id"]
        for r in gate_rows
        if r["side"] == "faulty" and r["gate"]["status"] == "MEMORY_REFERENCES_CLOSED"
    }
    eligible = [
        r
        for r in previous
        if r["case_id"] in closed
        and r["status"] == "PREFIX_IDENTICAL"
        and r["prefix"]["prefix_step_count"] > 0
    ]
    assert len(eligible) == frozen["eligible_inventory_rows"] == 105
    selected = eligible[0]
    assert selected["case_id"] == frozen["selected_case_id"]
    base = repo / "data/controlled_benchmark"
    registry = [
        json.loads(line) for line in (base / "registry.jsonl").read_text().splitlines()
    ]
    reg = next(r for r in registry if r["case_id"] == selected["case_id"])

    def task_rows(relative):
        return [
            r
            for r in map(json.loads, (base / relative).read_text().splitlines())
            if r["task_id"] == reg["task_id"]
        ]

    steps = task_rows(reg["paths"]["faulty_tracesteps"])
    memories = task_rows(reg["paths"]["faulty_memories"])
    session = task_rows(reg["paths"]["session"])[0]["session"]
    records = {m["memory_id"]: m for m in memories}
    by_id = {s["step_id"]: s for s in steps}
    positions = {s["step_id"]: i for i, s in enumerate(steps)}
    summary = json.loads((here / "run-001/SUMMARY.json").read_bytes())
    assert summary["diagnostic_passed"] and summary["primary_cutoff"] == "s_008"
    assert summary["cutoff_passes"] == summary["cutoffs_reported"] == 3
    assert summary["allowed_local_read_only_calls"] == 4
    assert (
        summary["historical_replay_admission"] == "UNADMITTED"
        and not summary["full_replay_executed"]
    )
    assert (
        not summary["guard_attempts"]
        and summary["model_calls"]
        == summary["embedding_calls"]
        == summary["paid_compute"]
        == 0
    )
    cuts = json.loads((here / "run-001/CUTS.json").read_bytes())
    post = json.loads((here / "followup-001/POST_FAILURE.json").read_bytes())
    assert (
        post["followup_passed"]
        and post["both_fault_roots_present"]
        and post["not_a_repaired_result"]
    )
    assert (
        post["model_calls"] == post["tool_calls"] == post["embedding_calls"] == 0
        and not post["guard_attempts"]
    )
    for cut in [*cuts, post]:
        assert cut["passed"] and all(cut["checks"].values())
        prefix = steps[: positions[cut["cutoff_step_id"]]]
        produced = [mid for s in prefix for mid in s["generated_memory_ids"]]
        assert not any(s["invalidated_memory_ids"] for s in prefix), (
            "this independent literal reference is scoped to the selected prefixes"
        )
        expected = {
            mid: {
                "status": "active",
                "content_sha256": sha(records[mid]["content"].encode()),
            }
            for mid in produced
        }
        assert cut["actual_memories"] == expected
        assert cut["context_active_memory_ids"] == sorted(expected)
        for mid in produced:
            writers = [s for s in prefix if mid in s["generated_memory_ids"]]
            assert (
                len(writers) == 1 and writers[0]["content"] == records[mid]["content"]
            )
        current_turn = int(by_id[cut["cutoff_step_id"]]["turn_id"].split("_")[1])
        assert cut["actual_history_ids"] == [
            f"user_input_{turn}" for turn in range(1, current_turn)
        ]
        assert cut["context_current_input_sha256"] == sha(
            session[current_turn - 1].encode()
        )
        assert all(
            positions[sid] < len(prefix) for sid in cut["context_dependency_ids"]
        )
    local = json.loads((here / "run-001/LOCAL_TOOLS.json").read_bytes())
    assert len(local) == 2
    for row in local:
        observation = json.loads(by_id[row["observation_step_id"]]["content"])
        assert (
            row["recorded_observation_sha256"]
            == row["first_result_sha256"]
            == row["repeat_result_sha256"]
            == version(observation)
        )
        assert row["recorded_args_sha256"] == version(
            by_id[row["action_step_id"]]["tool_args"]
        )
        assert (
            row["matches_recorded_observation"]
            and row["repeat_identical"]
            and row["no_error"]
        )
    native = json.loads((here / "native-reference-002/RESULTS.json").read_bytes())
    assert native == json.loads(
        (here / "native-reference-001/RESULTS.json").read_bytes()
    )
    assert native["passed"] and all(native["checks"].values())
    assert (
        not native["guard_attempts"]
        and native["model_calls"]
        == native["tool_calls"]
        == native["embedding_calls"]
        == 0
    )
    # Derive native serialization fields from the pinned dataclass declaration,
    # without importing its update or serialization implementation.
    tree = ast.parse((repo / "agent/memory_store.py").read_bytes())
    memory_class = next(
        node
        for node in tree.body
        if isinstance(node, ast.ClassDef) and node.name == "Memory"
    )
    field_names = [
        node.target.id for node in memory_class.body if isinstance(node, ast.AnnAssign)
    ]
    native_before = {}
    order = [
        mid for s in steps[: positions["s_046"]] for mid in s["generated_memory_ids"]
    ]
    for mid in order:
        row = {name: records[mid].get(name) for name in field_names}
        for name in ("created_at", "last_modified_at"):
            row[name] = datetime.fromisoformat(row[name]).isoformat()
        row["status"] = "active"
        native_before[mid] = row
    assert len(native_before) == 9
    original_hash = version(list(native_before.values()))
    assert native["arms"]["unchanged"]["native_store_sha256"] == original_hash
    assert native["arms"]["answer_only"]["native_store_sha256"] == original_hash
    roots = set(reg["faulty_memory_ids"])
    assert native["protected_ids"] == sorted(set(native_before) - roots)
    for mid in native["protected_ids"]:
        assert native["protected_full_record_sha256"][mid] == version(
            native_before[mid]
        )
    expected_view = {}
    for old, new in native["replacement_id_map"].items():
        link = native["source_links"][old]
        assert all(
            positions[link[key]] < positions["s_046"]
            for key in ("producer_step_id", "action_step_id", "observation_step_id")
        )
        observation = json.loads(by_id[link["observation_step_id"]]["content"])
        assert native["source_observation_payload_sha256"][old] == version(observation)
        prior = dict(native_before[old], status="superseded")
        del prior["last_modified_at"]
        assert native["changed_record_sha256_excluding_last_modified_at"][
            old
        ] == version(prior)
        updated = dict(
            native_before[old],
            memory_id=new,
            status="active",
            supersedes=old,
            content=json.dumps(observation, sort_keys=True, ensure_ascii=False),
            source="tool_observation",
            last_modified_by=link["observation_step_id"],
            derived_from=[],
            fault_type=None,
        )
        for name in (
            "fact_key",
            "fact_value",
            "entity_id",
            "valid_from",
            "valid_to",
            "oracle_role",
        ):
            updated[name] = None
        del updated["last_modified_at"]
        assert native["changed_record_sha256_excluding_last_modified_at"][
            new
        ] == version(updated)
        if link["tool_name"] == "check_refund_policy":
            expected_view["refund_window_days"] = observation["policy"]["window_days"]
        elif link["tool_name"] == "lookup_order":
            expected_view["order_status"] = observation["status"]
    assert len(expected_view) == 2
    assert (
        native["arms"]["answer_only"]["structured_remembered_view"]
        == native["arms"]["native_correction"]["structured_memory_read_after_reload"]
        == expected_view
    )
    assert (
        native["final_request_sha256"]
        == post["final_request_source_sha256"]
        == sha(session[-1].encode())
    )
    assert (
        not native["final_request_passed_to_source_copy"]
        and not native["filesystem_native_snapshot_written"]
    )
    manifest = here / "MANIFEST.json"
    if manifest.exists():
        files = json.loads(manifest.read_bytes())
        assert set(files) == {
            p.relative_to(here).as_posix()
            for p in here.rglob("*")
            if p.is_file() and p != manifest
        }
        for name, expected in files.items():
            assert sha((here / name).read_bytes()) == expected, name
    if reproduce:
        with tempfile.TemporaryDirectory(prefix="cutoff-state-reproduce-") as directory:
            for script, reference in (
                ("diagnose.py", "run-001"),
                ("post_failure.py", "followup-001"),
                ("native_reference.py", "native-reference-002"),
            ):
                output = Path(directory) / reference
                subprocess.run(
                    [
                        sys.executable,
                        "-B",
                        str(here / script),
                        "--source-root",
                        str(project),
                        "--output",
                        str(output),
                    ],
                    check=True,
                    capture_output=True,
                )
                assert sorted(p.name for p in output.iterdir()) == sorted(
                    p.name for p in (here / reference).iterdir()
                )
                for path in output.iterdir():
                    before = json.loads((here / reference / path.name).read_bytes())
                    after = json.loads(path.read_bytes())
                    if path.name == "SUMMARY.json":
                        before.pop("python")
                        after.pop("python")
                    assert before == after, f"{reference}/{path.name}"
    return {
        "passed": True,
        "source_files_checked_against_git_show": len(frozen["source_pins"]),
        "case_count": 1,
        "cutoffs_checked": 4,
        "local_tool_comparisons_checked": 2,
        "protected_native_records_checked": 7,
        "native_replacement_records_checked": 2,
        "scoped_fields_checked": 2,
        "exact_logical_reproduction": reproduce,
        "verification_local_tool_calls": 4 if reproduce else 0,
        "verification_in_memory_native_updates": 2 if reproduce else 0,
        "full_historical_replay_admission": "UNADMITTED",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-root", type=Path, required=True)
    parser.add_argument("--reproduce", action="store_true")
    parser.add_argument("--receipt", type=Path)
    args = parser.parse_args()
    result = verify(args.source_root, args.reproduce)
    if args.receipt:
        with args.receipt.open("x") as stream:
            json.dump(result, stream, indent=2, sort_keys=True)
            stream.write("\n")
    print(json.dumps(result, indent=2))
