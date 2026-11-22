"""Descriptive audit of pinned controlled trace pairs; never executes agents.

The source boundary owns path containment, Git provenance and duplicate detection.
Comparison owns the distinction between an absent onset and an identical prefix.
Only derived receipts are written, into a new directory chosen by the caller.
"""

import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys

REVISION = "713724491b9bbc6e55f0f9d8723da0eb0766ced7"
DATA = "data/controlled_benchmark"
IDENTITY = {"timestamp", "turn_id", "user_input_id", "step_type"}
DEPENDENCY = {
    "used_ids",
    "generated_memory_ids",
    "invalidated_memory_ids",
    "prev_step_ids",
}
CONTENT = {"content", "tool_name", "tool_args"}
MISSING = object()


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def json_bytes(value):
    return (
        json.dumps(value, indent=2, ensure_ascii=False, sort_keys=True) + "\n"
    ).encode()


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def index(rows, field):
    result = {}
    for row in rows:
        key = row[field]
        if key in result:
            raise ValueError(f"duplicate {field}: {key}")
        result[key] = row
    return result


def step_number(step_id):
    if not re.fullmatch(r"s_[0-9]+", step_id):
        raise ValueError(f"unorderable step ID: {step_id}")
    return int(step_id[2:])


def compare_prefix(clean_steps, faulty_steps, roots):
    """Compare records strictly before every root's earliest recorded producer.

    Numeric IDs define the released trace order, not causal time. Identity fields
    guard a same-event reading; even matching identity does not prove shared runs.
    """
    clean = index(clean_steps, "step_id")
    faulty = index(faulty_steps, "step_id")
    for rows in (clean, faulty):
        numbers = [step_number(sid) for sid in rows]
        if len(numbers) != len(set(numbers)) or numbers != sorted(numbers):
            raise ValueError("step IDs must be uniquely and numerically ordered")
    if not roots or len(set(roots)) != len(roots):
        raise ValueError("fault roots must be nonempty and unique")
    producers = {
        root: [
            sid
            for sid, row in faulty.items()
            if root in row.get("generated_memory_ids", [])
        ]
        for root in roots
    }
    absent = [root for root, ids in producers.items() if not ids]
    result = {
        "root_producers": producers,
        "roots_without_producer": absent,
        "cutoff_step": None,
        "prefix_step_count": None,
        "differences": None,
        "difference_kind": None,
    }
    if absent:
        result["status"] = (
            "NO_RECORDED_PRODUCER"
            if len(absent) == len(roots)
            else "PARTIAL_PRODUCER_COVERAGE"
        )
        return result
    cutoff = min(step_number(sid) for ids in producers.values() for sid in ids)
    ids = sorted(
        (sid for sid in clean.keys() | faulty.keys() if step_number(sid) < cutoff),
        key=step_number,
    )
    differences = []
    aligned = True
    for sid in ids:
        before, after = clean.get(sid), faulty.get(sid)
        if before is None or after is None:
            aligned = False
            differences.append(
                {"step": sid, "missing_from": "clean" if before is None else "faulty"}
            )
            continue
        fields = sorted(
            k
            for k in before.keys() | after.keys()
            if before.get(k, MISSING) != after.get(k, MISSING)
        )
        if fields:
            aligned = aligned and not bool(set(fields) & IDENTITY)
            differences.append(
                {
                    "step": sid,
                    "changed_fields": fields,
                    "clean_generated_ids": before.get("generated_memory_ids"),
                    "faulty_generated_ids": after.get("generated_memory_ids"),
                }
            )
    changed = {
        field for item in differences for field in item.get("changed_fields", [])
    }
    categories = []
    if changed & {"next_step_ids"}:
        categories.append("backlink")
    if changed & DEPENDENCY:
        categories.append("dependency")
    if changed & CONTENT:
        categories.append("content_or_tool")
    if changed - DEPENDENCY - CONTENT - {"next_step_ids"}:
        categories.append("other_metadata")
    result.update(
        cutoff_step=cutoff,
        prefix_step_count=len(ids),
        differences=differences,
        changed_field_counts=dict(
            Counter(
                field
                for item in differences
                for field in item.get("changed_fields", [])
            )
        ),
        change_categories=categories,
    )
    result["status"] = (
        "PREFIX_NOT_EVENT_ALIGNED"
        if not aligned
        else "PREFIX_DIFF_SAME_EVENT_IDENTITY"
        if differences
        else "PREFIX_IDENTICAL"
    )
    result["difference_kind"] = (
        "not_aligned"
        if not aligned
        else "identical"
        if not differences
        else "backlink_only"
        if changed <= {"next_step_ids"}
        else "substantive_fields"
    )
    return result


def reference_health(steps, memories):
    """Snapshot closure, not a historical-state reconstruction.

    Memory IDs have the declared m_ namespace. User and trace references are not
    evaluated here. Empty outputs are descriptive, not automatically defects.
    """
    index(steps, "step_id")
    records = index(memories, "memory_id")
    missing_used, missing_invalidated, missing_generated, empty = [], [], [], []
    produced = defaultdict(list)
    for step in steps:
        sid = step["step_id"]
        for field, target in (
            ("used_ids", missing_used),
            ("invalidated_memory_ids", missing_invalidated),
            ("generated_memory_ids", missing_generated),
        ):
            for mid in step.get(field, []):
                if mid.startswith("m_") and mid not in records:
                    target.append({"step": sid, "memory": mid})
        generated = step.get("generated_memory_ids", [])
        for mid in generated:
            produced[mid].append(sid)
        if (
            step["step_type"] in {"memory_write", "memory_update", "memory_consolidate"}
            and not generated
        ):
            empty.append(sid)
    return {
        "step_count": len(steps),
        "memory_count": len(memories),
        "missing_used_memory_references": missing_used,
        "missing_invalidated_memory_references": missing_invalidated,
        "missing_generated_memory_records": missing_generated,
        "empty_memory_outputs": empty,
        "multiple_producers": {
            mid: ids for mid, ids in produced.items() if len(ids) > 1
        },
    }


class Sources:
    """Read only files inside the pinned dataset and record the exact consumed bytes."""

    def __init__(self, project):
        self.repo = (project / "external/reading-010-memory-rollback").resolve()
        tree = subprocess.run(
            [
                "git",
                "--no-optional-locks",
                "-C",
                str(self.repo),
                "ls-tree",
                "-r",
                "-z",
                REVISION,
                "--",
                DATA,
            ],
            check=True,
            capture_output=True,
        ).stdout
        self.blobs = {}
        for item in tree.split(b"\0"):
            if item:
                metadata, path = item.split(b"\t", 1)
                _, kind, oid = metadata.decode().split()
                if kind == "blob":
                    self.blobs[path.decode()] = oid
        self.cache, self.inputs = {}, {}

    def read(self, relative):
        if relative in self.cache:
            return self.cache[relative]
        path = PurePosixPath(relative)
        if path.is_absolute() or ".." in path.parts:
            raise ValueError(f"unsafe dataset path: {relative}")
        name = f"{DATA}/{path.as_posix()}"
        resolved = (self.repo / name).resolve()
        if not resolved.is_relative_to(self.repo / DATA):
            raise ValueError(f"source escapes dataset: {relative}")
        raw = resolved.read_bytes()
        blob = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
        if self.blobs.get(name) != blob:
            raise ValueError(f"source does not match pinned revision: {name}")
        rows = [
            json.loads(line, object_pairs_hook=unique_object)
            for line in raw.splitlines()
            if line.strip()
        ]
        self.inputs[name] = {
            "sha256": digest(raw),
            "git_blob": blob,
            "bytes": len(raw),
            "rows": len(rows),
        }
        self.cache[relative] = rows
        return rows

    def task(self, relative, task):
        rows = [row for row in self.read(relative) if row["task_id"] == task]
        if not rows:
            raise ValueError(f"no records for task {task} in {relative}")
        return rows

    def check_unchanged(self):
        for name, pin in self.inputs.items():
            if digest((self.repo / name).read_bytes()) != pin["sha256"]:
                raise ValueError(f"source changed during audit: {name}")


def cases(sources, registry):
    results = []
    for row in registry:
        result = {
            key: row[key]
            for key in (
                "case_id",
                "domain",
                "task_id",
                "fault_types",
                "faulty_memory_ids",
            )
        }
        try:
            domain, task = row["domain"], row["task_id"]
            cs = sources.task(f"{domain}/clean/clean_tracesteps.jsonl", task)
            cm = sources.task(f"{domain}/clean/clean_memories.jsonl", task)
            fs = sources.task(row["paths"]["faulty_tracesteps"], task)
            fm = sources.task(row["paths"]["faulty_memories"], task)
            result.update(
                prefix=compare_prefix(cs, fs, row["faulty_memory_ids"]),
                clean=reference_health(cs, cm),
                faulty=reference_health(fs, fm),
            )
            absent_roots = sorted(
                set(row["faulty_memory_ids"]) - set(index(fm, "memory_id"))
            )
            if absent_roots:
                raise ValueError(
                    f"registry roots absent from faulty snapshot: {absent_roots}"
                )
            result["status"] = result["prefix"]["status"]
        except (ValueError, KeyError, TypeError, OSError) as error:
            result.update(
                status="INVALID_CASE", error=f"{type(error).__name__}: {error}"
            )
        results.append(result)
    return results


def aggregate(rows):
    result = {
        "cases": len(rows),
        "statuses": dict(Counter(row["status"] for row in rows)),
        "difference_kinds": dict(
            Counter(
                row["prefix"]["difference_kind"] or "unassessable"
                for row in rows
                if row["status"] != "INVALID_CASE"
            )
        ),
    }
    for side in ("clean", "faulty"):
        valid = [row[side] for row in rows if row["status"] != "INVALID_CASE"]
        result[side] = {"assessed_cases": len(valid)}
        for metric in (
            "missing_used_memory_references",
            "missing_invalidated_memory_references",
            "missing_generated_memory_records",
            "empty_memory_outputs",
            "multiple_producers",
        ):
            result[side][metric] = {
                "cases": sum(bool(row[metric]) for row in valid),
                "occurrences": sum(len(row[metric]) for row in valid),
            }
    return result


def summarize(rows):
    output = {"all": aggregate(rows)}
    for key in ("domain", "fault_types"):
        groups = defaultdict(list)
        for row in rows:
            label = "+".join(sorted(row[key])) if key == "fault_types" else row[key]
            groups[label].append(row)
        output[key] = {
            label: aggregate(group) for label, group in sorted(groups.items())
        }
    return output


def source_inventory(sources, registry):
    names = set()
    for row in registry:
        names.update(
            (
                row["paths"]["faulty_tracesteps"],
                row["paths"]["faulty_memories"],
                f"{row['domain']}/clean/clean_tracesteps.jsonl",
                f"{row['domain']}/clean/clean_memories.jsonl",
            )
        )
    for name in sorted(names):
        sources.read(name)


def run(project, output, freeze_only=False):
    sources = Sources(project)
    registry = sources.read("registry.jsonl")
    if len(registry) != 150 or len(index(registry, "case_id")) != 150:
        raise ValueError("registry must contain exactly 150 unique cases")
    if len({(row["domain"], row["task_id"]) for row in registry}) != 150:
        raise ValueError("registry must contain 150 distinct domain/task keys")
    source_inventory(sources, registry)
    script_dir = Path(__file__).resolve().parent
    implementation = {
        name: digest((script_dir / name).read_bytes())
        for name in ("audit.py", "test_audit.py", "PROTOCOL.md")
    }
    binding = {
        "source_revision": REVISION,
        "inputs": sources.inputs,
        "implementation": implementation,
    }
    sources.check_unchanged()
    if freeze_only:
        with output.open("xb") as stream:
            stream.write(json_bytes(binding))
        return
    frozen = json.loads((script_dir / "FREEZE.json").read_bytes())
    if binding != frozen:
        raise ValueError("input/implementation differs from frozen audit")
    results = cases(sources, registry)
    summary = summarize(results)
    sources.check_unchanged()
    output.mkdir(parents=True, exist_ok=False)
    (output / "INPUTS.json").write_bytes(json_bytes(binding))
    (output / "CASES.jsonl").write_text(
        "".join(
            json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n"
            for row in results
        )
    )
    (output / "SUMMARY.json").write_bytes(json_bytes(summary))
    valid = not summary["all"]["statuses"].get("INVALID_CASE", 0)
    receipt = {
        "complete_registry": len(results) == 150,
        "domain_slices_accounted": sum(g["cases"] for g in summary["domain"].values())
        == 150,
        "fault_slices_accounted": sum(
            g["cases"] for g in summary["fault_types"].values()
        )
        == 150,
        "all_cases_valid": valid,
        "source_pins_unchanged": True,
        "python": sys.version,
        "new_model_calls": 0,
        "paid_compute": 0,
    }
    witness = next(
        row
        for row in results
        if row["domain"] == "shopping" and row["task_id"] == "shopping_task_032"
    )
    receipt["known_witness_reproduced"] = (
        witness["status"] == "PREFIX_DIFF_SAME_EVENT_IDENTITY"
        and witness["prefix"]["cutoff_step"] == 63
        and [(x["step"], x["changed_fields"]) for x in witness["prefix"]["differences"]]
        == [("s_058", ["generated_memory_ids"]), ("s_059", ["generated_memory_ids"])]
        and {x["memory"] for x in witness["faulty"]["missing_used_memory_references"]}
        == {"m_010", "m_011"}
    )
    receipt["passed"] = all(
        receipt[name]
        for name in (
            "complete_registry",
            "domain_slices_accounted",
            "fault_slices_accounted",
            "all_cases_valid",
            "source_pins_unchanged",
            "known_witness_reproduced",
        )
    )
    (output / "VALIDATION.json").write_bytes(json_bytes(receipt))
    print(
        json.dumps(
            {"output": str(output), "passed": receipt["passed"], "all": summary["all"]},
            indent=2,
        )
    )
    if not receipt["passed"]:
        raise SystemExit("Audit report blocked: see VALIDATION.json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--freeze-only", action="store_true")
    args = parser.parse_args()
    run(args.source_root, args.output, args.freeze_only)
