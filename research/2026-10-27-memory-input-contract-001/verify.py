"""Independent SQL left-join check of all source reference occurrences."""

import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def verify(project, reproduce):
    here = Path(__file__).resolve().parent
    freeze = json.loads((here / "FREEZE.json").read_bytes())
    for name, expected in freeze["implementation"].items():
        assert sha((here / name).read_bytes()) == expected, name
    prior = here.parent / "2026-10-27-controlled-prefix-audit-001"
    assert (
        sha((prior / "MANIFEST.json").read_bytes()) == freeze["prior_manifest_sha256"]
    )
    for name, expected in json.loads((prior / "MANIFEST.json").read_bytes()).items():
        assert sha((prior / name).read_bytes()) == expected, name
    repo = project / "external/reading-010-memory-rollback"
    data = {}
    for name, pin in freeze["inputs"].items():
        raw = (repo / name).read_bytes()
        assert sha(raw) == pin["sha256"], name
        git_bytes = subprocess.run(
            [
                "git",
                "--no-optional-locks",
                "-C",
                str(repo),
                "show",
                freeze["source_revision"] + ":" + name,
            ],
            check=True,
            capture_output=True,
        ).stdout
        assert raw == git_bytes, name
        data[name.removeprefix("data/controlled_benchmark/")] = [
            json.loads(line) for line in raw.splitlines() if line.strip()
        ]
    registry = data["registry.jsonl"]
    rows = [
        json.loads(line)
        for line in (here / "run-001/CASES.jsonl").read_text().splitlines()
    ]
    assert len(registry) == 150 and len(rows) == 300
    assert [(r["case_id"], r["side"]) for r in rows] == [
        (r["case_id"], side) for r in registry for side in ("faulty", "clean")
    ]
    assert len({(r["case_id"], r["side"]) for r in rows}) == 300
    connection = sqlite3.connect(":memory:")
    connection.execute(
        "CREATE TABLE memories (packet INTEGER, memory_id TEXT, PRIMARY KEY(packet, memory_id))"
    )
    connection.execute(
        "CREATE TABLE refs (packet INTEGER, ordinal INTEGER, step_id TEXT, field TEXT, pos INTEGER, memory_id TEXT)"
    )
    ref_totals, unchecked = Counter(), Counter()
    for packet, row in enumerate(rows):
        reg = registry[packet // 2]
        assert (
            row["task_id"] == reg["task_id"]
            and row["domain"] == reg["domain"]
            and row["fault_types"] == reg["fault_types"]
        )
        expected_paths = (
            {
                "steps": reg["paths"]["faulty_tracesteps"],
                "memories": reg["paths"]["faulty_memories"],
            }
            if row["side"] == "faulty"
            else {
                "steps": f"{reg['domain']}/clean/clean_tracesteps.jsonl",
                "memories": f"{reg['domain']}/clean/clean_memories.jsonl",
            }
        )
        assert row["source_paths"] == expected_paths
        steps = [
            r for r in data[expected_paths["steps"]] if r["task_id"] == row["task_id"]
        ]
        memories = [
            r
            for r in data[expected_paths["memories"]]
            if r["task_id"] == row["task_id"]
        ]
        assert len({s["step_id"] for s in steps}) == len(steps)
        assert len({m["memory_id"] for m in memories}) == len(memories)
        assert all(
            isinstance(m["content"], str)
            and m["memory_id"].startswith("m_")
            and len(m["memory_id"]) > 2
            for m in memories
        )
        for memory in memories:
            connection.execute(
                "INSERT INTO memories VALUES (?, ?)", (packet, memory["memory_id"])
            )
        ordinal = 0
        for step in steps:
            assert step["step_id"].startswith("s_") and len(step["step_id"]) > 2
            for field in ("used_ids", "generated_memory_ids", "invalidated_memory_ids"):
                assert isinstance(step[field], list) and all(
                    isinstance(mid, str) and mid for mid in step[field]
                )
                for position, mid in enumerate(step[field]):
                    if not mid.startswith("m_"):
                        assert field == "used_ids"
                        unchecked[packet] += 1
                        continue
                    assert len(mid) > 2
                    connection.execute(
                        "INSERT INTO refs VALUES (?, ?, ?, ?, ?, ?)",
                        (packet, ordinal, step["step_id"], field, position, mid),
                    )
                    ref_totals[packet] += 1
                    ordinal += 1
        assert row["gate"]["counts"]["step_records"] == len(steps)
        assert row["gate"]["counts"]["memory_records"] == len(memories)
    missing = defaultdict(list)
    query = """
        SELECT r.packet, r.step_id, r.field, r.pos, r.memory_id
        FROM refs AS r LEFT JOIN memories AS m
          ON m.packet = r.packet AND m.memory_id = r.memory_id
        WHERE m.memory_id IS NULL
        ORDER BY r.packet, r.ordinal
    """
    for packet, sid, field, position, mid in connection.execute(query):
        missing[packet].append(
            {
                "step_id": sid,
                "field": field,
                "reference_index": position,
                "memory_id": mid,
            }
        )
    for packet, row in enumerate(rows):
        gate = row["gate"]
        expected_status = (
            "UNRESOLVED_MEMORY_REFERENCES"
            if missing[packet]
            else "MEMORY_REFERENCES_CLOSED"
        )
        assert gate["status"] == expected_status and not gate["errors"]
        assert gate["unresolved"] == missing[packet]
        assert gate["may_continue_to_other_checks"] == (not missing[packet])
        assert gate["contract"] == "trace-memory-closure/1"
        assert gate["task_id"] == row["task_id"]
        assert gate["counts"]["memory_reference_occurrences"] == ref_totals[packet]
        assert (
            gate["counts"]["unchecked_nonmemory_used_occurrences"] == unchecked[packet]
        )
        assert gate["counts"]["unresolved_occurrences"] == len(missing[packet])
        for field in ("historical_state", "semantic_support", "replay_admission"):
            assert gate[field] == "UNASSESSED"
    connection.close()
    summary = json.loads((here / "run-001/SUMMARY.json").read_bytes())
    groups = {
        "all": {"all": rows},
        "side": defaultdict(list),
        "domain": defaultdict(list),
        "fault_types": defaultdict(list),
        "side_domain_fault_types": defaultdict(list),
    }
    for row in rows:
        fault = "+".join(sorted(row["fault_types"]))
        groups["side"][row["side"]].append(row)
        groups["domain"][row["domain"]].append(row)
        groups["fault_types"][fault].append(row)
        groups["side_domain_fault_types"][
            f"{row['side']}/{row['domain']}/{fault}"
        ].append(row)
    for partition, labels in groups.items():
        assert sum(len(group) for group in labels.values()) == 300
        for label, members in labels.items():
            observed = (
                summary["all"] if partition == "all" else summary[partition][label]
            )
            assert observed == {
                "packets": len(members),
                "statuses": dict(Counter(r["gate"]["status"] for r in members)),
                "unresolved_by_field": dict(
                    Counter(
                        ref["field"] for r in members for ref in r["gate"]["unresolved"]
                    )
                ),
                "invalid_error_codes": {},
            }
    validation = json.loads((here / "run-001/VALIDATION.json").read_bytes())
    assert validation["passed"]
    assert json.loads((here / "run-001/INPUTS.json").read_bytes()) == freeze
    own_manifest = here / "MANIFEST.json"
    if own_manifest.exists():
        files = json.loads(own_manifest.read_bytes())
        assert set(files) == {
            p.relative_to(here).as_posix()
            for p in here.rglob("*")
            if p.is_file() and p != own_manifest
        }
        for name, expected in files.items():
            assert sha((here / name).read_bytes()) == expected, name
    test_output = None
    if reproduce:
        tests = subprocess.run(
            [sys.executable, "-B", "-m", "unittest", "-v", "test_memory_input"],
            cwd=here,
            check=True,
            capture_output=True,
            text=True,
        )
        test_output = tests.stdout + tests.stderr
        with tempfile.TemporaryDirectory(prefix="memory-input-reproduce-") as directory:
            output = Path(directory) / "run"
            subprocess.run(
                [
                    sys.executable,
                    "-B",
                    str(here / "run_gate.py"),
                    "--source-root",
                    str(project),
                    "--output",
                    str(output),
                ],
                check=True,
                capture_output=True,
            )
            for name in ("INPUTS.json", "CASES.jsonl", "SUMMARY.json"):
                assert (here / "run-001" / name).read_bytes() == (
                    output / name
                ).read_bytes(), name
            assert json.loads((output / "VALIDATION.json").read_bytes())["passed"]
    return {
        "passed": True,
        "pinned_files_checked_against_git_show": len(freeze["inputs"]),
        "independent_baseline": "SQLite in-memory task-packet-scoped LEFT JOIN",
        "packets_checked": len(rows),
        "unresolved_occurrences": sum(len(refs) for refs in missing.values()),
        "all_declared_slices_recounted": True,
        "exact_reproduction": reproduce,
        "conformance_tests_output": test_output,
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
    print(
        json.dumps(
            {k: v for k, v in result.items() if k != "conformance_tests_output"},
            indent=2,
        )
    )
