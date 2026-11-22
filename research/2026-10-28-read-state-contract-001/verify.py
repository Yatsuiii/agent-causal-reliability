"""Independent state-table/SQL audit and source-derived native fixture recount."""

import ast
from datetime import datetime
import hashlib
import json
from pathlib import Path
import sqlite3

HERE = Path(__file__).resolve().parent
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
    for name, want in freeze["pins"].items():
        assert digest(name) == want, name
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
    assert [r["case_id"] for r in rows] == freeze["cases"] and len(rows) == 40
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

    db = sqlite3.connect(":memory:")
    db.execute("create table cases(kind text,t int,s int,d int,f int)")
    fixture_source = None
    study003 = None
    for row in rows:
        reg = registry[row["case_id"]]
        task = reg["task_id"]
        steps = task_rows(reg["paths"]["faulty_tracesteps"], task)
        memories = task_rows(reg["paths"]["faulty_memories"], task)
        session = task_rows(reg["paths"]["session"], task)[0]["session"]
        index = next(
            i
            for i, s in enumerate(steps)
            if s["user_input_id"] == f"user_input_{len(session)}"
        )
        step = steps[index]
        assert step["step_type"] == "memory_read"
        produced = {mid for s in steps for mid in s["generated_memory_ids"]}
        state = {
            m["memory_id"]: "UNASSESSED_PRETRACE"
            for m in memories
            if m["memory_id"] not in produced
        }
        table = {m["memory_id"]: m for m in memories}
        prefix_records = {}
        for s in steps[:index]:
            for mid in s["generated_memory_ids"]:
                state[mid] = "active"
                prefix_records[mid] = {**table[mid], "status": "active"}
            if s["step_type"] in (
                "memory_update",
                "memory_consolidate",
                "memory_delete",
            ):
                for mid in s["invalidated_memory_ids"]:
                    if mid in state:
                        state[mid] = (
                            "deleted"
                            if s["step_type"] == "memory_delete"
                            else "superseded"
                        )
                        prefix_records[mid]["status"] = state[mid]
        expected = {
            "TRACE_PREFIX": {
                mid: state.get(
                    mid, "NOT_YET_PRODUCED" if mid in table else "MISSING_RECORD"
                )
                for mid in step["used_ids"]
            },
            "PROVIDED_SNAPSHOT": {
                mid: table[mid]["status"] if mid in table else "MISSING_RECORD"
                for mid in step["used_ids"]
            },
        }
        for mode, dispositions in expected.items():
            view = row["views"][mode]
            assert (
                view["state_mode"] == mode
                and view["requested_dispositions"] == dispositions
            )
            invalid = sorted(
                mid
                for mid, status in dispositions.items()
                if status not in ("active", "UNASSESSED_PRETRACE")
            )
            unknown = sorted(
                mid
                for mid, status in dispositions.items()
                if status == "UNASSESSED_PRETRACE"
            )
            assert (
                view["incompatible_ids"] == invalid
                and view["unassessed_ids"] == unknown
            )
            assert view["status"] == (
                "READ_IDS_NOT_VISIBLE"
                if invalid
                else "UNASSESSED_INITIAL_STATE"
                if unknown
                else "READ_IDS_VISIBLE"
            )
            future = (
                sorted(
                    {mid for s in steps[index:] for mid in s["generated_memory_ids"]}
                    & set(table)
                )
                if mode == "PROVIDED_SNAPSHOT"
                else []
            )
            assert view["snapshot_future_produced_ids"] == future
            assert view["full_historical_replay"] == "UNASSESSED"
        assert row["input_memories_sha256"] == version(memories) and row[
            "prefix_steps_sha256"
        ] == version(steps[:index])
        differing = sorted(
            mid
            for mid in step["used_ids"]
            if expected["TRACE_PREFIX"][mid] != expected["PROVIDED_SNAPSHOT"][mid]
        )
        assert row["requested_state_disagreements"] == differing
        db.execute(
            "insert into cases values(?,?,?,?,?)",
            (
                row["fault_class"],
                row["views"]["TRACE_PREFIX"]["status"] == "READ_IDS_VISIBLE",
                row["views"]["PROVIDED_SNAPSHOT"]["status"] == "READ_IDS_VISIBLE",
                bool(differing),
                bool(row["views"]["PROVIDED_SNAPSHOT"]["snapshot_future_produced_ids"]),
            ),
        )
        if task == "customer_support_task_019":
            fixture_source = (list(prefix_records.values()), memories, session, step)
        if task == "customer_support_task_003":
            study003 = {mode: row["views"][mode]["status"] for mode in expected}
    result = read(HERE / "run-001/RESULTS.json")
    total = db.execute(
        "select count(*),sum(t),sum(s),sum(d),sum(f) from cases"
    ).fetchone()
    assert total == (40, 30, 38, 12, 3)
    assert (
        result["summary"]["cases"] == 40
        and result["summary"]["cases_with_requested_state_disagreement"] == 12
        and result["summary"]["cases_with_snapshot_future_ids"] == 3
    )
    assert result["summary"]["trace_prefix_statuses"] == {
        "READ_IDS_VISIBLE": 30,
        "READ_IDS_NOT_VISIBLE": 10,
    }
    assert result["summary"]["provided_snapshot_statuses"] == {
        "READ_IDS_VISIBLE": 38,
        "READ_IDS_NOT_VISIBLE": 2,
    }
    for kind, n, t, s, d, f in db.execute(
        "select kind,count(*),sum(t),sum(s),sum(d),sum(f) from cases group by kind"
    ):
        group = result["by_class"][kind]
        assert (
            group["cases"] == n
            and group["cases_with_requested_state_disagreement"] == d
            and group["cases_with_snapshot_future_ids"] == f
        )
        assert (
            group["trace_prefix_statuses"].get("READ_IDS_VISIBLE", 0) == t
            and group["provided_snapshot_statuses"].get("READ_IDS_VISIBLE", 0) == s
        )
    fixture = read(HERE / "run-001/NATIVE_FIXTURE.json")
    tree = ast.parse((REPO / "agent/memory_store.py").read_bytes())
    cls = next(
        n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "Memory"
    )
    fields = [n.target.id for n in cls.body if isinstance(n, ast.AnnAssign)]
    before, snapshot, session, step = fixture_source
    for mode, records in (("TRACE_PREFIX", before), ("PROVIDED_SNAPSHOT", snapshot)):
        native_rows = []
        for record in records:
            native = {name: record.get(name) for name in fields}
            for name in ("created_at", "last_modified_at"):
                native[name] = datetime.fromisoformat(native[name]).isoformat()
            native_rows.append(native)
        expected_ids = sorted(
            r["memory_id"] for r in native_rows if r["status"] == "active"
        )
        observed = fixture["modes"][mode]
        assert observed["returned_ids"] == expected_ids and observed[
            "returned_count"
        ] == len(expected_ids)
        assert observed["loaded_store_sha256"] == version(native_rows)
        assert observed["recorded_read_ids"] == sorted(step["used_ids"])
        assert observed["matches_recorded_id_set"] == (
            expected_ids == sorted(step["used_ids"])
        )
        assert (
            observed["query_sha256"] == hashlib.sha256(session[-1].encode()).hexdigest()
        )
    assert (
        fixture["modes"]["TRACE_PREFIX"]["returned_count"] == 4
        and fixture["modes"]["PROVIDED_SNAPSHOT"]["returned_count"] == 5
    )
    assert (
        fixture["local_embedding_failure_stubs"] == 2
        and fixture["native_retrieval_calls"] == 2
    )
    assert (
        fixture["provider_embedding_calls"]
        == fixture["model_calls"]
        == fixture["native_repair_updates"]
        == 0
    )
    assert study003 == {
        "TRACE_PREFIX": "READ_IDS_VISIBLE",
        "PROVIDED_SNAPSHOT": "READ_IDS_VISIBLE",
    }
    assert "Ran 5 tests" in (HERE / "TESTS.txt").read_text() and (
        HERE / "TESTS.txt"
    ).read_text().rstrip().endswith("OK")
    return {
        "verified": True,
        "cases_checked": 40,
        "trace_prefix_visible": 30,
        "provided_snapshot_visible": 38,
        "requested_state_disagreements": 12,
        "snapshot_future_record_cases": 3,
        "native_fixture_returned_counts": {"TRACE_PREFIX": 4, "PROVIDED_SNAPSHOT": 5},
        "prior_admitted_task003_visibility": study003,
        "pins_checked": len(freeze["pins"]),
        "verification_native_retrieval_calls": 0,
        "provider_model_embedding_calls": 0,
        "full_historical_replay": "UNASSESSED; explicit state contract and injection timing still required",
    }


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2, sort_keys=True))
