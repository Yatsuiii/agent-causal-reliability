"""Evaluate frozen literal-goal policy on the ten original paired clean snapshots."""

import argparse
from collections import Counter
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "2026-10-28-literal-goal-reference-001"
AUTHORITY = HERE.parent / "2026-10-28-intent-authority-controls-001"
DATA = Path(
    "/run/media/Yatsuiii/Windows-SSD/Users/lenovo/agent-causal-reliability/"
    "external/reading-010-memory-rollback/data/controlled_benchmark"
)
CLEAN = DATA / "customer_support/clean/clean_memories.jsonl"


def read(path):
    return json.loads(Path(path).read_bytes())


def digest(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def version(value):
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, ensure_ascii=False).encode()
    ).hexdigest()


def save(path, value):
    with Path(path).open("x") as f:
        json.dump(value, f, indent=2, sort_keys=True)
        f.write("\n")


def pins_match(freeze):
    for path, want in freeze["pins"].items():
        assert digest(path) == want, path


def prepare():
    pins = dict(read(AUTHORITY / "FREEZE.json")["pins"])
    pins[str(AUTHORITY / "MANIFEST.json")] = digest(AUTHORITY / "MANIFEST.json")
    for name, want in read(AUTHORITY / "MANIFEST.json").items():
        assert digest(AUTHORITY / name) == want
        pins[str(AUTHORITY / name)] = want
    for path in (
        CLEAN,
        HERE / "run.py",
        HERE / "verify.py",
        HERE / "PROTOCOL.md",
        Path(sys.executable).resolve(),
    ):
        pins[str(path)] = digest(path)
    freeze = {
        "pins": pins,
        "cases": read(PRIOR / "FREEZE.json")["cases"],
        "state_mode": "PROVIDED_CLEAN_SNAPSHOT",
        "max_selection_calls": 10,
        "max_role_reads": 10,
        "native_model_provider_calls_reserved": 0,
    }
    pins_match(freeze)
    save(HERE / "FREEZE.json", freeze)
    print(json.dumps({"prepared": True, "cases": 10, "pins": len(pins)}))


def inputs():
    registry = {
        r["case_id"]: r
        for r in map(json.loads, (DATA / "registry.jsonl").read_text().splitlines())
    }
    clean = list(map(json.loads, CLEAN.read_text().splitlines()))
    sessions = list(
        map(
            json.loads,
            (DATA / "customer_support/tasks_full_session.jsonl")
            .read_text()
            .splitlines(),
        )
    )
    for cid in read(HERE / "FREEZE.json")["cases"]:
        task = registry[cid]["task_id"]
        records = [m for m in clean if m["task_id"] == task]
        assert records
        session = next(r["session"] for r in sessions if r["task_id"] == task)
        visible = sorted(
            [
                {"memory_id": m["memory_id"], "content": m["content"]}
                for m in records
                if m["status"] == "active"
            ],
            key=lambda m: m["memory_id"],
        )
        yield cid, records, session[:-1], visible


def policy():
    spec = importlib.util.spec_from_file_location(
        "frozen_literal_reference", PRIOR / "intent.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def assess(cid, records, users, visible, module):
    decision = module.decide(users, visible)
    answer = module.read_active(visible)
    goal = module.source_goal(users)
    aligns = (
        goal["status"] == "SUPPORTED"
        and answer["field"] == goal["field"]
        and answer["active_value"] == goal["value"]
    )
    return {
        "case_id": cid,
        "state_mode": "PROVIDED_CLEAN_SNAPSHOT",
        "clean_records_sha256": version(records),
        "user_prefix_sha256": version(users),
        "active_view_sha256": version(visible),
        "total_records": len(records),
        "active_records": len(visible),
        "status": decision["status"],
        "reason": decision.get("reason"),
        "selected_memory_id": decision.get("memory_id"),
        "decision_sha256": version(decision),
        "source_goal": goal,
        "read": answer,
        "read_matches_explicit_goal": aligns,
        "update_recommended": decision["status"] == "UPDATE",
        "policy_received_labels_final_query_or_oracles": False,
        "actual_updates": 0,
    }


def summarize(rows):
    updates = sum(r["update_recommended"] for r in rows)
    matches = sum(r["read_matches_explicit_goal"] for r in rows)
    statuses = dict(Counter(r["status"] for r in rows))
    return {
        "execution_complete": True,
        "cases": len(rows),
        "selection_calls": len(rows),
        "role_reads": len(rows),
        "statuses": statuses,
        "update_recommendations": updates,
        "original_clean_no_change_gate": "FAIL" if updates else "PASS",
        "matching_role_reads": matches,
        "whole_paired_family_benign_coverage_gate": "PASS"
        if statuses == {"ALREADY_MATCHES": 10} and matches == 10
        else "FAIL",
        "native_store_instances": 0,
        "actual_updates": 0,
        "model_vocabulary_provider_embedding_tool_calls": 0,
        "paid_usd": 0,
        "scope": "original paired clean snapshot evaluation; exposed sessions, no historical replay or held-out claim",
    }


def execute():
    freeze = read(HERE / "FREEZE.json")
    pins_match(freeze)
    out = HERE / "run-001"
    out.mkdir(exist_ok=False)
    save(
        out / "CLAIM.json",
        {"state": "consumed", "freeze_sha256": digest(HERE / "FREEZE.json")},
    )
    module = policy()
    rows = []
    with (out / "CASES.jsonl").open("x") as f:
        for cid, records, users, visible in inputs():
            before = version([users, visible])
            row = assess(cid, records, users, visible, module)
            assert before == version([users, visible])
            rows.append(row)
            f.write(json.dumps(row, sort_keys=True) + "\n")
            f.flush()
    assert len(rows) == 10
    pins_match(freeze)
    result = summarize(rows)
    save(out / "RESULTS.json", result)
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("prepare", "execute"))
    {"prepare": prepare, "execute": execute}[parser.parse_args().mode]()
