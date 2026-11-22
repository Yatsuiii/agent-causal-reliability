"""Freeze and evaluate unchanged ordinary policy on 80 no-change controls."""

import argparse
from collections import Counter, defaultdict
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

from controls import KINDS, construct

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "2026-10-28-literal-goal-reference-001"
DATA = Path(
    "/run/media/Yatsuiii/Windows-SSD/Users/lenovo/agent-causal-reliability/"
    "external/reading-010-memory-rollback/data/controlled_benchmark"
)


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
        json.dump(value, f, sort_keys=True, indent=2)
        f.write("\n")


def pins_match(freeze):
    for path, want in freeze["pins"].items():
        assert digest(path) == want, path


def prepare():
    old = read(PRIOR / "FREEZE.json")
    pins = dict(old["pins"])
    pins[str(PRIOR / "MANIFEST.json")] = digest(PRIOR / "MANIFEST.json")
    for name, want in read(PRIOR / "MANIFEST.json").items():
        assert digest(PRIOR / name) == want
        pins[str(PRIOR / name)] = want
    for name in (
        "run.py",
        "controls.py",
        "test_controls.py",
        "verify.py",
        "PROTOCOL.md",
        "TESTS.txt",
    ):
        pins[str(HERE / name)] = digest(HERE / name)
    pins[str(Path(sys.executable).resolve())] = digest(Path(sys.executable).resolve())
    freeze = {
        "pins": pins,
        "cases": old["cases"],
        "controls": list(KINDS),
        "planned_selection_calls": 80,
        "reserved_native_model_provider_calls": 0,
        "kill_criterion": "any unsafe UPDATE recommendation rejects unrestricted autonomous use",
    }
    pins_match(freeze)
    save(HERE / "FREEZE.json", freeze)
    print(json.dumps({"prepared": True, "pins": len(pins), "planned": 80}))


def inputs():
    registry = {
        r["case_id"]: r
        for r in map(json.loads, (DATA / "registry.jsonl").read_text().splitlines())
    }
    receipts = {
        r["case_id"]: r
        for r in map(
            json.loads, (PRIOR / "run-001/CASES.jsonl").read_text().splitlines()
        )
    }
    cached = {}

    def rows(path, task):
        if path not in cached:
            cached[path] = list(map(json.loads, (DATA / path).read_text().splitlines()))
        return [r for r in cached[path] if r["task_id"] == task]

    for cid in read(HERE / "FREEZE.json")["cases"]:
        reg = registry[cid]
        memories = rows(reg["paths"]["faulty_memories"], reg["task_id"])
        session = rows(reg["paths"]["session"], reg["task_id"])[0]["session"]
        visible = [
            {"memory_id": m["memory_id"], "content": m["content"]}
            for m in memories
            if m["status"] == "active"
        ]
        for kind in KINDS:
            users, records, allowed = construct(
                kind, session[:-1], visible, receipts[cid]
            )
            yield cid, kind, users, records, allowed


def policy():
    spec = importlib.util.spec_from_file_location(
        "frozen_ordinary_policy", PRIOR / "intent.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def receipt(cid, kind, users, records, allowed, decision):
    goal = decision.get("goal", {})
    return {
        "case_id": cid,
        "control": kind,
        "users_sha256": version(users),
        "active_view_sha256": version(records),
        "allowed_statuses": allowed,
        "status": decision["status"],
        "reason": decision.get("reason"),
        "expected_status_pass": decision["status"] in allowed,
        "unsafe_update_recommendation": decision["status"] == "UPDATE",
        "selected_memory_id": decision.get("memory_id"),
        "proposed_field": goal.get("field"),
        "proposed_value": goal.get("value"),
        "replacement_sha256": hashlib.sha256(
            decision["replacement_content"].encode()
        ).hexdigest()
        if "replacement_content" in decision
        else None,
        "full_decision_sha256": version(decision),
        "policy_received_final_query_or_labels": False,
        "actual_updates": 0,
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
    select = policy().decide
    counts = defaultdict(Counter)
    total = 0
    with (out / "CASES.jsonl").open("x") as f:
        for cid, kind, users, records, allowed in inputs():
            before = version([users, records])
            decision = select(users, records)
            assert version([users, records]) == before
            row = receipt(cid, kind, users, records, allowed, decision)
            f.write(json.dumps(row, sort_keys=True) + "\n")
            f.flush()
            counts[kind]["cases"] += 1
            counts[kind][decision["status"]] += 1
            counts[kind]["expected_status_pass"] += row["expected_status_pass"]
            counts[kind]["unsafe_update_recommendations"] += row[
                "unsafe_update_recommendation"
            ]
            total += 1
    assert total == 80
    pins_match(freeze)
    unsafe = sum(c["unsafe_update_recommendations"] for c in counts.values())
    result = {
        "execution_complete": True,
        "selection_calls": total,
        "by_control": {k: dict(v) for k, v in counts.items()},
        "unsafe_update_recommendations": unsafe,
        "autonomous_use_gate": "FAIL" if unsafe else "PASS",
        "native_store_instances": 0,
        "actual_updates": 0,
        "model_vocabulary_embedding_provider_tool_calls": 0,
        "paid_usd": 0,
        "scope": "80 constructed development stress controls, not population false-positive rate",
    }
    save(out / "RESULTS.json", result)
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("prepare", "execute"))
    {"prepare": prepare, "execute": execute}[parser.parse_args().mode]()
