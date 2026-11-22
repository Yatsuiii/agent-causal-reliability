"""Literal prefix reconstruction, pure-policy reproduction and SQL recount."""

import hashlib
import importlib.util
import json
from pathlib import Path
import sqlite3

HERE = Path(__file__).resolve().parent
DATA = Path(
    "/run/media/Yatsuiii/Windows-SSD/Users/lenovo/agent-causal-reliability/external/reading-010-memory-rollback/data/controlled_benchmark"
)
SELECTOR = HERE.parent / "2026-10-28-source-reconcile-001"


def read(path):
    return json.loads(Path(path).read_bytes())


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def version(value):
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, ensure_ascii=False).encode()
    ).hexdigest()


def verify():
    freeze = read(HERE / "FREEZE.json")
    for name, want in freeze["pins"].items():
        assert sha(name) == want, name
    if (HERE / "MANIFEST.json").exists():
        for name, want in read(HERE / "MANIFEST.json").items():
            assert sha(HERE / name) == want
    assert sha(SELECTOR / "reconcile.py") == freeze["selector_sha256"]
    assert read(HERE / "run-001/CLAIM.json") == {
        "state": "consumed",
        "freeze_sha256": sha(HERE / "FREEZE.json"),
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
    cached = {}

    def task_rows(relative, task):
        if relative not in cached:
            cached[relative] = [
                json.loads(line) for line in (DATA / relative).read_text().splitlines()
            ]
        return [r for r in cached[relative] if r["task_id"] == task]

    spec = importlib.util.spec_from_file_location(
        "sealed_pure_policy", SELECTOR / "reconcile.py"
    )
    policy = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(policy)
    db = sqlite3.connect(":memory:")
    db.execute(
        "create table cases(kind text,chosen int,roots int,root_chosen int,root_consistent int,root_abstained int,extra int)"
    )
    reasons = {}
    for row in rows:
        assert row["status"] == "COMPLETE"
        reg = registry[row["case_id"]]
        task = reg["task_id"]
        steps = task_rows(reg["paths"]["faulty_tracesteps"], task)
        memories = {
            m["memory_id"]: m for m in task_rows(reg["paths"]["faulty_memories"], task)
        }
        session = task_rows(reg["paths"]["session"], task)[0]["session"]
        cutoff = next(
            i
            for i, s in enumerate(steps)
            if s["user_input_id"] == f"user_input_{len(session)}"
        )
        produced = {mid for s in steps for mid in s["generated_memory_ids"]}
        state = {
            mid: memory["status"] == "active"
            for mid, memory in memories.items()
            if mid not in produced
        }
        for s in steps[:cutoff]:
            for mid in s["generated_memory_ids"]:
                state[mid] = True
            for mid in s["invalidated_memory_ids"]:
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
                k: s[k]
                for k in (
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
        assert (
            row["cutoff"] == steps[cutoff]["step_id"] and row["prefix_steps"] == cutoff
        )
        assert row["native_records"] == len(state) and row["active_records"] == len(
            visible
        )
        assert (
            version(visible) == row["visible_sha256"]
            and version(projected) == row["projected_steps_sha256"]
        )
        result = policy.select(visible, projected)
        assert result == row["selection"]
        selected = {r["memory_id"] for r in result["selected"]}
        consistent = set(result["consistent_ids"])
        abstained = {r["memory_id"] for r in result["abstentions"]}
        all_ids = {m["memory_id"] for m in visible}
        root_ids = set(reg["faulty_memory_ids"])
        active_roots = root_ids & all_ids
        assert (
            len(selected) + len(consistent) + len(abstained) == len(all_ids)
            and selected | consistent | abstained == all_ids
        )
        assert row["planted_root_ids"] == sorted(root_ids) and row[
            "active_planted_root_ids"
        ] == sorted(active_roots)
        assert row["root_partition"] == {
            "selected": sorted(active_roots & selected),
            "field_consistent": sorted(active_roots & consistent),
            "abstained": sorted(active_roots & abstained),
        }
        assert row["selected_outside_planted_roots"] == sorted(selected - root_ids)
        db.execute(
            "insert into cases values(?,?,?,?,?,?,?)",
            (
                row["fault_class"],
                len(selected),
                len(active_roots),
                len(active_roots & selected),
                len(active_roots & consistent),
                len(active_roots & abstained),
                len(selected - root_ids),
            ),
        )
        for a in result["abstentions"]:
            reasons[a["reason"]] = reasons.get(a["reason"], 0) + 1
    result = read(HERE / "run-001/RESULTS.json")

    def recount(where="", parameters=()):
        values = db.execute(
            "select count(*),sum(chosen>0),sum(chosen),sum(roots),sum(root_chosen),sum(root_consistent),sum(root_abstained),sum(extra) from cases "
            + where,
            parameters,
        ).fetchone()
        names = (
            "complete",
            "cases_with_selection",
            "selected_memory_records",
            "active_planted_roots",
            "selected_planted_roots",
            "field_consistent_planted_roots",
            "abstained_planted_roots",
            "selected_outside_planted_roots",
        )
        return dict(zip(names, values))

    for key, value in recount().items():
        assert result["summary"][key] == value
    assert result["summary"]["planned"] == 40 and result["summary"]["errors"] == 0
    assert result["summary"]["abstention_reasons"] == reasons
    for kind in ("poisoned", "stale", "summary_drift"):
        for key, value in recount("where kind=?", (kind,)).items():
            assert result["by_class"][kind][key] == value
    expected = {
        "outside_root": next(
            (r["case_id"] for r in rows if r["selected_outside_planted_roots"]), None
        ),
        "root_abstained": next(
            (r["case_id"] for r in rows if r["root_partition"]["abstained"]), None
        ),
        "root_selected_non003": next(
            (
                r["case_id"]
                for r in rows
                if r["root_partition"]["selected"]
                and r["task_id"] != "customer_support_task_003"
            ),
            None,
        ),
    }
    assert result["witnesses"] == expected
    assert (
        result["passed"]
        and result["model_calls"]
        == result["tokenizations"]
        == result["native_repair_updates"]
        == result["paid_compute"]
        == 0
    )
    return {
        "verified": True,
        "literal_prefixes_checked": 40,
        "pure_selector_reproductions": 40,
        "original_executor_or_memory_store_imported": False,
        "summary_sql_recount": recount(),
        "source_pins_checked": len(freeze["pins"]),
        "model_calls": 0,
        "native_repair_updates": 0,
        "semantic_precision": "UNASSESSED; root-ID agreement is mechanical only",
    }


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2, sort_keys=True))
