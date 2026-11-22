"""Independently recount trace receipts and optionally reproduce original calls."""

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


def verify(project, reproduce):
    here = Path(__file__).resolve().parent
    frozen = json.loads((here / "FREEZE.json").read_bytes())
    repo = project / "external/reading-010-memory-rollback"
    for name, expected in frozen["implementation"].items():
        assert sha((here / name).read_bytes()) == expected, name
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
    prior = here.parent / "2026-10-27-controlled-prefix-audit-001"
    assert (
        sha((prior / "MANIFEST.json").read_bytes()) == frozen["prior_manifest_sha256"]
    )
    manifest = json.loads((prior / "MANIFEST.json").read_bytes())
    for name, expected in manifest.items():
        assert sha((prior / name).read_bytes()) == expected, name
    previous = [
        json.loads(line)
        for line in (prior / "run-001/CASES.jsonl").read_text().splitlines()
    ]
    selected = [r for r in previous if r["faulty"]["missing_used_memory_references"]]
    assert [r["case_id"] for r in selected] == frozen["selected_case_ids"]
    assert len(selected) == 6
    rows = [
        json.loads(p.read_bytes())
        for p in sorted((here / "run-001").glob("case-*.json"))
    ]
    assert [r["case_id"] for r in rows] == frozen["selected_case_ids"]
    summary = json.loads((here / "run-001/SUMMARY.json").read_bytes())
    assert summary["passed"] and not summary["errors"] and not summary["guard_attempts"]
    assert summary["source_unchanged"] and not summary["full_replay_executed"]
    assert summary["new_model_calls"] == summary["paid_compute"] == 0
    assert (
        summary["valid_cases"]
        == summary["processed_cases"]
        == summary["selected_cases"]
        == 6
    )
    uses = nodes = warnings = cuts = clean_present = faulty_present = clean_active = (
        faulty_active
    ) = 0
    dispositions, verdicts = Counter(), Counter()
    for old, row in zip(selected, rows, strict=True):
        assert row["loader_accepted"]
        assert row["registry_fault_types"] == old["fault_types"]
        refs = old["faulty"]["missing_used_memory_references"]
        assert (
            row["missing_use_references"] == row["omitted_support_references"] == refs
        )
        assert (
            row["missing_memory_ids"]
            == row["missing_graph_nodes"]
            == sorted({ref["memory"] for ref in refs})
        )
        assert row["unchanged_trace_validator_probe"]["accepted"]
        assert row["clean_trace_validator_control"]["accepted"]
        assert (
            row["actual_planned_setup"]["first_replay_step_id"]
            in row["plan"]["replay_step_ids"]
        )
        assert not row["actual_planned_setup"]["unresolved_ids_present"]
        uses += len(refs)
        nodes += len(row["missing_memory_ids"])
        warnings += len(row["graph_warnings"])
        expected_cuts = {ref["step"] for ref in refs}
        assert {
            cut["consumer_step"] for cut in row["unchanged_prefix_diagnostics"]
        } == expected_cuts
        for cut in row["unchanged_prefix_diagnostics"]:
            assert cut["diagnostic_not_planned_replay_state"]
            expected_ids = sorted(
                {ref["memory"] for ref in refs if ref["step"] == cut["consumer_step"]}
            )
            assert cut["referenced_missing_ids"] == expected_ids
            faulty = cut["prefixes"]["faulty"]
            clean = cut["prefixes"]["clean_reference"]
            assert faulty["missing_ids_present_in_store"] == []
            assert faulty["missing_ids_in_context_active_memories"] == []
            assert clean["missing_ids_present_in_store"] == expected_ids
            assert clean["missing_ids_in_context_active_memories"] == expected_ids
            faulty_present += len(faulty["missing_ids_present_in_store"])
            clean_present += len(clean["missing_ids_present_in_store"])
            faulty_active += len(faulty["missing_ids_in_context_active_memories"])
            clean_active += len(clean["missing_ids_in_context_active_memories"])
            cuts += 1
            dispositions[cut["plan_disposition"]] += 1
            verdicts[str(cut["support_verdict_if_checked"])] += 1
    assert uses == summary["omitted_support_references"] == 35
    assert nodes == summary["missing_memory_case_identities"] == 13
    assert cuts == summary["diagnostic_consumer_cuts"] == 21
    assert (
        summary["loader_accepted_cases"]
        == summary["planned_setup_accepted_cases"]
        == summary["unchanged_validator_accepted_cases"]
        == 6
    )
    assert json.loads((here / "run-001/INPUTS.json").read_bytes()) == frozen
    controls = json.loads((here / "run-001/CONTROLS.json").read_bytes())
    assert controls["constructed_absent_memory_probe"]["accepted"]
    assert not controls["constructed_dangling_step_probe"]["accepted"]
    assert controls["these_are_not_released_cases"]
    for filename in summary["imported_upstream_modules"].values():
        assert filename in frozen["source_pins"]
    own_manifest = here / "MANIFEST.json"
    if own_manifest.exists():
        pins = json.loads(own_manifest.read_bytes())
        assert set(pins) == {
            p.relative_to(here).as_posix()
            for p in here.rglob("*")
            if p.is_file() and p != own_manifest
        }
        for name, expected in pins.items():
            assert sha((here / name).read_bytes()) == expected, name
    if reproduce:
        with tempfile.TemporaryDirectory(prefix="replay-source-trace-") as directory:
            output = Path(directory) / "run"
            subprocess.run(
                [
                    sys.executable,
                    "-B",
                    str(here / "trace.py"),
                    "--source-root",
                    str(project),
                    "--output",
                    str(output),
                ],
                check=True,
                capture_output=True,
            )
            originals = sorted(p.name for p in (here / "run-001").iterdir())
            assert originals == sorted(p.name for p in output.iterdir())
            for name in originals:
                before = json.loads((here / "run-001" / name).read_bytes())
                after = json.loads((output / name).read_bytes())
                if name == "SUMMARY.json":
                    before.pop("python")
                    after.pop("python")
                assert before == after, name
    return {
        "passed": True,
        "pinned_files_checked_against_git_show": len(frozen["source_pins"]),
        "source_cases_checked": len(rows),
        "consumer_cuts_checked": cuts,
        "missing_use_occurrences": uses,
        "case_memory_identities": nodes,
        "graph_warning_count": warnings,
        "faulty_present_occurrences": faulty_present,
        "clean_present_occurrences": clean_present,
        "faulty_context_active_occurrences": faulty_active,
        "clean_context_active_occurrences": clean_active,
        "diagnostic_plan_dispositions": dict(dispositions),
        "diagnostic_support_verdicts_if_checked": dict(verdicts),
        "contract_controls_checked": 2,
        "reproduced": reproduce,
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
