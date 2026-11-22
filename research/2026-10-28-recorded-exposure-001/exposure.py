"""Literal recorded ID exposure, separated from replay and semantic validity."""

from collections import Counter
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
STATE = HERE.parent / "2026-10-28-read-state-contract-001"
PRIOR = HERE.parent / "2026-10-28-retrieval-boundary-001"
REPO = Path(
    "/run/media/Yatsuiii/Windows-SSD/Users/lenovo/agent-causal-reliability/external/reading-010-memory-rollback"
)
DATA = REPO / "data/controlled_benchmark"
SENTINEL = "shopping/stale/shopping_task_017/m_f011+m_f000"
spec = importlib.util.spec_from_file_location(
    "sealed_read_visibility", STATE / "read_visibility.py"
)
visibility = importlib.util.module_from_spec(spec)
spec.loader.exec_module(visibility)


def version(value):
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, ensure_ascii=False).encode()
    ).hexdigest()


def analyze(case_id, task_id, roots, steps, memories, final_user):
    """Report observations without filling absent history or inferring content."""
    if len(roots) != len(set(roots)) or not roots:
        raise ValueError("unique nonempty registry roots required")
    for rows, field in ((steps, "step_id"), (memories, "memory_id")):
        if len({row[field] for row in rows}) != len(rows):
            raise ValueError("duplicate record ID")
        if any(row["task_id"] != task_id for row in rows):
            raise ValueError("mixed task packet")
    for step in steps:
        for field in ("used_ids", "generated_memory_ids", "invalidated_memory_ids"):
            value = step[field]
            if (
                type(value) is not list
                or any(type(i) is not str for i in value)
                or len(value) != len(set(value))
            ):
                raise ValueError("unique string ID array required")
    events = []
    for index, step in enumerate(steps):
        if step["step_type"] != "memory_read":
            continue
        used = list(step["used_ids"])
        events.append(
            {
                "case_id": case_id,
                "step_id": step["step_id"],
                "trace_index": index,
                "user_input_id": step["user_input_id"],
                "used_ids": used,
                "used_registry_roots": [root for root in roots if root in used],
                "not_used_registry_roots": [root for root in roots if root not in used],
                "views": {
                    mode: visibility.check_read(steps, memories, index, state_mode=mode)
                    for mode in ("TRACE_PREFIX", "PROVIDED_SNAPSHOT")
                },
                "recorded_read_sha256": version(step),
                "historical_content_version": "UNASSESSED",
                "retrieval_provider_scores": "UNRECORDED",
            }
        )
    final = [event for event in events if event["user_input_id"] == final_user]
    table = {m["memory_id"]: m for m in memories}
    seen = {root for event in events for root in event["used_registry_roots"]}
    row = {
        "case_id": case_id,
        "task_id": task_id,
        "fault_class": case_id.split("/")[1],
        "registry_roots": list(roots),
        "read_events": len(events),
        "read_events_with_registry_root": sum(
            bool(e["used_registry_roots"]) for e in events
        ),
        "root_read_edges": sum(len(e["used_registry_roots"]) for e in events),
        "roots_ever_read": [root for root in roots if root in seen],
        "roots_never_read": [root for root in roots if root not in seen],
        "missing_root_records": [root for root in roots if root not in table],
        "root_content_sha256": {
            root: hashlib.sha256(table[root]["content"].encode()).hexdigest()
            for root in roots
            if root in table
        },
        "final_user_input_id": final_user,
        "final_read_count": len(final),
        "final_read_status": "MISSING"
        if not final
        else "UNIQUE"
        if len(final) == 1
        else "MULTIPLE",
        "unique_final_read": final[0] if len(final) == 1 else None,
        "packet_hashes": {"steps": version(steps), "memories": version(memories)},
        "historical_replay": "UNADMITTED",
        "semantic_conflict_truth": "NOT_ADJUDICATED",
    }
    return row, events


def summarize(rows, events):
    final = [
        row["unique_final_read"] for row in rows if row["unique_final_read"] is not None
    ]
    return {
        "cases": len(rows),
        "unique_tasks": len({r["task_id"] for r in rows}),
        "registry_root_slots": sum(len(r["registry_roots"]) for r in rows),
        "read_events": len(events),
        "read_events_with_registry_root": sum(
            bool(e["used_registry_roots"]) for e in events
        ),
        "root_read_edges": sum(len(e["used_registry_roots"]) for e in events),
        "cases_with_any_root_read": sum(bool(r["roots_ever_read"]) for r in rows),
        "root_slots_ever_read": sum(len(r["roots_ever_read"]) for r in rows),
        "missing_root_record_slots": sum(len(r["missing_root_records"]) for r in rows),
        "final_read_statuses": dict(Counter(r["final_read_status"] for r in rows)),
        "unique_final_reads_with_any_root": sum(
            bool(e["used_registry_roots"]) for e in final
        ),
        "unique_final_reads_with_all_roots": sum(
            bool(r["unique_final_read"])
            and len(r["unique_final_read"]["used_registry_roots"])
            == len(r["registry_roots"])
            for r in rows
        ),
        "final_root_read_edges": sum(len(e["used_registry_roots"]) for e in final),
        "all_read_visibility": {
            mode: dict(Counter(e["views"][mode]["status"] for e in events))
            for mode in ("TRACE_PREFIX", "PROVIDED_SNAPSHOT")
        },
        "final_read_visibility": {
            mode: dict(Counter(e["views"][mode]["status"] for e in final))
            for mode in ("TRACE_PREFIX", "PROVIDED_SNAPSHOT")
        },
        "reads_with_future_snapshot_records": sum(
            bool(e["views"]["PROVIDED_SNAPSHOT"]["snapshot_future_produced_ids"])
            for e in events
        ),
    }
