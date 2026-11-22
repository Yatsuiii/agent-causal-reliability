"""Frozen, offline 300-packet conformance sweep for trace-memory-closure/1."""

import argparse
from collections import Counter, defaultdict
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

from memory_input import check_input

PRIOR = "2026-10-27-controlled-prefix-audit-001"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def write_json(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, indent=2, sort_keys=True)
        stream.write("\n")


def pinned_sources(project):
    """Reuse the sealed prior source reader after checking every archived file."""
    prior = Path(__file__).resolve().parent.parent / PRIOR
    manifest = json.loads((prior / "MANIFEST.json").read_bytes())
    for name, expected in manifest.items():
        if sha((prior / name).read_bytes()) != expected:
            raise ValueError(f"prior artifact changed: {name}")
    spec = importlib.util.spec_from_file_location(
        "sealed_source_reader", prior / "audit.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    sources = module.Sources(project)
    registry = sources.read("registry.jsonl")
    module.source_inventory(sources, registry)
    frozen = json.loads((prior / "FREEZE.json").read_bytes())
    if sources.inputs != frozen["inputs"]:
        raise ValueError("source bytes differ from prior corpus audit")
    if len(registry) != 150 or len({row["case_id"] for row in registry}) != 150:
        raise ValueError("expected 150 distinct registry cases")
    if len({(row["domain"], row["task_id"]) for row in registry}) != 150:
        raise ValueError("expected 150 distinct domain/task keys")
    sources.check_unchanged()
    return sources, registry, prior


def aggregate(rows):
    fields = Counter()
    for row in rows:
        for ref in row["gate"]["unresolved"] or []:
            fields[ref["field"]] += 1
    return {
        "packets": len(rows),
        "statuses": dict(Counter(row["gate"]["status"] for row in rows)),
        "unresolved_by_field": dict(fields),
        "invalid_error_codes": dict(
            Counter(error["code"] for row in rows for error in row["gate"]["errors"])
        ),
    }


def summarize(rows):
    result = {"all": aggregate(rows)}
    for key in ("side", "domain", "fault_types"):
        groups = defaultdict(list)
        for row in rows:
            label = "+".join(sorted(row[key])) if key == "fault_types" else row[key]
            groups[label].append(row)
        result[key] = {
            label: aggregate(group) for label, group in sorted(groups.items())
        }
    result["side_domain_fault_types"] = {}
    groups = defaultdict(list)
    for row in rows:
        groups[
            (row["side"], row["domain"], "+".join(sorted(row["fault_types"])))
        ].append(row)
    for key, group in sorted(groups.items()):
        result["side_domain_fault_types"]["/".join(key)] = aggregate(group)
    return result


def run(project, output, freeze_only=False):
    sources, registry, prior = pinned_sources(project)
    here = Path(__file__).resolve().parent
    binding = {
        "source_revision": "713724491b9bbc6e55f0f9d8723da0eb0766ced7",
        "inputs": sources.inputs,
        "prior_manifest_sha256": sha((prior / "MANIFEST.json").read_bytes()),
        "implementation": {
            name: sha((here / name).read_bytes())
            for name in (
                "memory_input.py",
                "test_memory_input.py",
                "run_gate.py",
                "CONTRACT.md",
            )
        },
    }
    if freeze_only:
        write_json(output, binding)
        return
    if binding != json.loads((here / "FREEZE.json").read_bytes()):
        raise ValueError("code, contract or source changed since freeze")
    rows = []
    for reg in registry:
        for side in ("faulty", "clean"):
            paths = (
                {
                    "steps": reg["paths"]["faulty_tracesteps"],
                    "memories": reg["paths"]["faulty_memories"],
                }
                if side == "faulty"
                else {
                    "steps": f"{reg['domain']}/clean/clean_tracesteps.jsonl",
                    "memories": f"{reg['domain']}/clean/clean_memories.jsonl",
                }
            )
            # The admission function receives only this side's task packet. Registry
            # roots, labels and the opposite side are never passed to it.
            steps = sources.task(paths["steps"], reg["task_id"])
            memories = sources.task(paths["memories"], reg["task_id"])
            rows.append(
                {
                    "case_id": reg["case_id"],
                    "task_id": reg["task_id"],
                    "domain": reg["domain"],
                    "fault_types": reg["fault_types"],
                    "side": side,
                    "source_paths": paths,
                    "gate": check_input(reg["task_id"], steps, memories),
                }
            )
    summary = summarize(rows)
    previous = [
        json.loads(line)
        for line in (prior / "run-001/CASES.jsonl").read_text().splitlines()
    ]
    old_missing = {
        r["case_id"]: r
        for r in previous
        if r["faulty"]["missing_used_memory_references"]
    }
    new_faulty = {r["case_id"]: r for r in rows if r["side"] == "faulty"}
    known_matches = []
    for cid, old in old_missing.items():
        gate = new_faulty[cid]["gate"]
        comparisons = []
        for field, key in (
            ("used_ids", "missing_used_memory_references"),
            ("invalidated_memory_ids", "missing_invalidated_memory_references"),
        ):
            observed = [
                {"step": ref["step_id"], "memory": ref["memory_id"]}
                for ref in gate["unresolved"] or []
                if ref["field"] == field
            ]
            comparisons.append(observed == old["faulty"][key])
        known_matches.append(
            gate["status"] == "UNRESOLVED_MEMORY_REFERENCES" and all(comparisons)
        )
    validation = {
        "all_300_packets_accounted": len(rows) == 300,
        "all_150_clean_closed": summary["side"]["clean"]["statuses"]
        == {"MEMORY_REFERENCES_CLOSED": 150},
        "all_six_known_faulty_rejections_match": len(known_matches) == 6
        and all(known_matches),
        "known_35_used_and_4_invalidated_reproduced": sum(
            len(old["faulty"]["missing_used_memory_references"])
            for old in old_missing.values()
        )
        == 35
        and sum(
            len(old["faulty"]["missing_invalidated_memory_references"])
            for old in old_missing.values()
        )
        == 4
        and all(known_matches),
        "no_invalid_source_packet": not summary["all"]["statuses"].get(
            "INVALID_INPUT", 0
        ),
        "every_partition_accounts_for_300": all(
            sum(group["packets"] for group in summary[key].values()) == 300
            for key in ("side", "domain", "fault_types", "side_domain_fault_types")
        ),
        "no_replay_admission_claim": all(
            r["gate"]["replay_admission"] == "UNASSESSED"
            and r["gate"]["historical_state"] == "UNASSESSED"
            and r["gate"]["semantic_support"] == "UNASSESSED"
            for r in rows
        ),
    }
    sources.check_unchanged()
    validation["source_pins_unchanged"] = True
    validation["passed"] = all(validation.values())
    validation.update(python=sys.version, model_calls=0, paid_compute=0, replay_runs=0)
    output.mkdir(parents=True, exist_ok=False)
    write_json(output / "INPUTS.json", binding)
    with (output / "CASES.jsonl").open("x") as stream:
        for row in rows:
            stream.write(json.dumps(row, sort_keys=True) + "\n")
    write_json(output / "SUMMARY.json", summary)
    write_json(output / "VALIDATION.json", validation)
    print(
        json.dumps(
            {
                "output": str(output),
                "passed": validation["passed"],
                "side": summary["side"],
            },
            indent=2,
        )
    )
    if not validation["passed"]:
        raise SystemExit("conformance blocked; complete receipts retained")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--freeze-only", action="store_true")
    args = parser.parse_args()
    run(args.source_root, args.output, args.freeze_only)
