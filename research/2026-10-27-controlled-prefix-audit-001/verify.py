"""Check sealed receipts directly against source bytes, without importing audit.py."""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def verify(project, reproduce=False):
    bundle = Path(__file__).resolve().parent
    repo = project / "external/reading-010-memory-rollback"
    frozen = json.loads((bundle / "FREEZE.json").read_bytes())
    for name, expected in frozen["implementation"].items():
        assert sha((bundle / name).read_bytes()) == expected, name
    data = {}
    for name, pin in frozen["inputs"].items():
        raw = (repo / name).read_bytes()
        assert sha(raw) == pin["sha256"], name
        committed = subprocess.run(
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
        assert raw == committed, name
        data[name.removeprefix("data/controlled_benchmark/")] = [
            json.loads(line) for line in raw.splitlines() if line.strip()
        ]
    registry = data["registry.jsonl"]
    cases = [
        json.loads(line)
        for line in (bundle / "run-001/CASES.jsonl").read_text().splitlines()
    ]
    assert len(cases) == len(registry) == 150
    assert [r["case_id"] for r in cases] == [r["case_id"] for r in registry]
    assert len({r["case_id"] for r in cases}) == 150
    summary = json.loads((bundle / "run-001/SUMMARY.json").read_bytes())
    witnesses = []
    all_namespace_ids = set()
    for reg, row in zip(registry, cases, strict=True):
        domain, task = reg["domain"], reg["task_id"]
        selected = {}
        for side in ("clean", "faulty"):
            for kind, field in (("steps", "tracesteps"), ("memories", "memories")):
                name = (
                    f"{domain}/clean/clean_{field}.jsonl"
                    if side == "clean"
                    else reg["paths"][f"faulty_{field}"]
                )
                selected[side, kind] = [r for r in data[name] if r["task_id"] == task]
        clean = {r["step_id"]: r for r in selected["clean", "steps"]}
        faulty = {r["step_id"]: r for r in selected["faulty", "steps"]}
        producers = {
            mid: [
                s["step_id"]
                for s in faulty.values()
                if mid in s["generated_memory_ids"]
            ]
            for mid in reg["faulty_memory_ids"]
        }
        assert producers == row["prefix"]["root_producers"]
        missing = sum(not ids for ids in producers.values())
        if missing:
            status = (
                "NO_RECORDED_PRODUCER"
                if missing == len(producers)
                else "PARTIAL_PRODUCER_COVERAGE"
            )
            assert row["prefix"]["differences"] is None
        else:
            cut = min(int(sid[2:]) for ids in producers.values() for sid in ids)
            before = {sid: s for sid, s in clean.items() if int(sid[2:]) < cut}
            after = {sid: s for sid, s in faulty.items() if int(sid[2:]) < cut}
            identity = ("timestamp", "turn_id", "user_input_id", "step_type")
            aligned = before.keys() == after.keys() and all(
                all(before[sid].get(key) == after[sid].get(key) for key in identity)
                for sid in before
            )
            status = (
                "PREFIX_NOT_EVENT_ALIGNED"
                if not aligned
                else "PREFIX_IDENTICAL"
                if before == after
                else "PREFIX_DIFF_SAME_EVENT_IDENTITY"
            )
            assert cut == row["prefix"]["cutoff_step"]
            expected = sorted(
                sid
                for sid in before.keys() | after.keys()
                if before.get(sid) != after.get(sid)
            )
            assert expected == sorted(
                item["step"] for item in row["prefix"]["differences"]
            )
        assert status == row["status"], reg["case_id"]
        for side in ("clean", "faulty"):
            steps, memories = selected[side, "steps"], selected[side, "memories"]
            memory_ids = {m["memory_id"] for m in memories}
            all_namespace_ids.update(memory_ids)
            for field, metric in (
                ("used_ids", "missing_used_memory_references"),
                ("invalidated_memory_ids", "missing_invalidated_memory_references"),
                ("generated_memory_ids", "missing_generated_memory_records"),
            ):
                expected = [
                    {"step": s["step_id"], "memory": mid}
                    for s in steps
                    for mid in s[field]
                    if mid.startswith("m_") and mid not in memory_ids
                ]
                assert expected == row[side][metric]
            empty = [
                s["step_id"]
                for s in steps
                if s["step_type"]
                in ("memory_write", "memory_update", "memory_consolidate")
                and not s["generated_memory_ids"]
            ]
            assert empty == row[side]["empty_memory_outputs"]
        # Post-hoc descriptive witnesses, not an added primary acceptance gate.
        cm = {m["memory_id"]: m for m in selected["clean", "memories"]}
        for mid in sorted(
            {ref["memory"] for ref in row["faulty"]["missing_used_memory_references"]}
        ):
            writers = [s for s in clean.values() if mid in s["generated_memory_ids"]]
            retained = []
            for writer in writers:
                matching = faulty.get(writer["step_id"])
                retained.append(
                    {
                        "step": writer["step_id"],
                        "faulty_event_present": matching is not None,
                        "content_equal": matching is not None
                        and writer["content"] == matching["content"],
                        "timestamp_equal": matching is not None
                        and writer["timestamp"] == matching["timestamp"],
                        "faulty_generated_ids": matching.get("generated_memory_ids")
                        if matching
                        else None,
                    }
                )
            witnesses.append(
                {
                    "case_id": reg["case_id"],
                    "memory_id": mid,
                    "clean_memory_present": mid in cm,
                    "clean_content_matches_producer": len(writers) == 1
                    and mid in cm
                    and cm[mid]["content"] == writers[0]["content"],
                    "producers": retained,
                }
            )
    assert all(mid.startswith("m_") for mid in all_namespace_ids)
    for field in ("all", "domain", "fault_types"):
        groups = {"all": summary["all"]} if field == "all" else summary[field]
        for label, group in groups.items():
            rows = (
                cases
                if field == "all"
                else [
                    r
                    for r in cases
                    if (
                        r["domain"]
                        if field == "domain"
                        else "+".join(sorted(r["fault_types"]))
                    )
                    == label
                ]
            )
            assert group["cases"] == len(rows)
            assert group["statuses"] == dict(Counter(r["status"] for r in rows))
            for side in ("clean", "faulty"):
                for metric, totals in group[side].items():
                    if metric == "assessed_cases":
                        assert totals == len(rows)
                    else:
                        assert totals == {
                            "cases": sum(bool(r[side][metric]) for r in rows),
                            "occurrences": sum(len(r[side][metric]) for r in rows),
                        }
    assert json.loads((bundle / "run-001/INPUTS.json").read_bytes()) == frozen
    assert json.loads((bundle / "run-001/VALIDATION.json").read_bytes())["passed"]
    manifest = bundle / "MANIFEST.json"
    if manifest.exists():
        entries = json.loads(manifest.read_bytes())
        actual = {
            p.relative_to(bundle).as_posix()
            for p in bundle.rglob("*")
            if p.is_file() and p != manifest
        }
        assert actual == set(entries), "bundle file inventory changed"
        for name, expected in entries.items():
            assert sha((bundle / name).read_bytes()) == expected, name
    repeated = False
    if reproduce:
        with tempfile.TemporaryDirectory(
            prefix="controlled-prefix-reproduce-"
        ) as directory:
            output = Path(directory) / "run"
            result = subprocess.run(
                [
                    sys.executable,
                    "-B",
                    str(bundle / "audit.py"),
                    "--source-root",
                    str(project),
                    "--output",
                    str(output),
                ],
                check=True,
                capture_output=True,
                text=True,
            )
            assert result.returncode == 0
            for name in ("INPUTS.json", "CASES.jsonl", "SUMMARY.json"):
                assert (output / name).read_bytes() == (
                    bundle / "run-001" / name
                ).read_bytes(), name
            assert json.loads((output / "VALIDATION.json").read_bytes())["passed"]
            repeated = True
    return {
        "passed": True,
        "cases_independently_checked": len(cases),
        "pinned_files_checked_against_git_show": len(frozen["inputs"]),
        "all_slices_recounted": True,
        "exact_reproduction": repeated,
        "posthoc_witnesses": witnesses,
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
            {k: v for k, v in result.items() if k != "posthoc_witnesses"}, indent=2
        )
    )
