"""Separate registered follow-up at the same case's final-request boundary."""

import argparse
import json
from pathlib import Path

from diagnose import inspect_cut, preparation, sha, write_json


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--freeze-only", action="store_true")
    args = parser.parse_args()
    bundles, selected, trace, gate, evidence, original_binding = preparation(
        args.source_root
    )
    here = Path(__file__).resolve().parent
    if original_binding != json.loads((here / "FREEZE.json").read_bytes()):
        raise ValueError("original frozen diagnostic changed")
    binding = {
        "original_binding": original_binding,
        "cutoff_step_id": "s_046",
        "implementation": {
            name: sha((here / name).read_bytes())
            for name in ("post_failure.py", "FOLLOWUP_PROTOCOL.md")
        },
    }
    if args.freeze_only:
        write_json(args.output, binding)
        return
    if binding != json.loads((here / "FOLLOWUP_FREEZE.json").read_bytes()):
        raise ValueError("follow-up inputs/code changed")
    offline = trace.OfflineBoundary()
    offline.install(evidence.repo)
    driver = offline.driver
    reg = evidence.registry[selected["case_id"]]
    paths = reg["paths"]
    steps, memories, session, labels = driver._load_and_validate_case_records(
        str(evidence.repo / trace.DATA / paths["faulty_memories"]),
        str(evidence.repo / trace.DATA / paths["faulty_tracesteps"]),
        str(evidence.repo / trace.DATA / paths["session"]),
        reg["task_id"],
        sorted(reg["faulty_memory_ids"]),
    )
    closure = gate.check_input(reg["task_id"], steps, memories)
    if closure["status"] != "MEMORY_REFERENCES_CLOSED":
        raise ValueError("input closure failed before graph")
    graph = driver.build_dependency_graph(reg["task_id"], steps, memories, session)
    receipt = inspect_cut(offline, graph, {}, steps, memories, session, "s_046", False)
    receipt["both_fault_roots_present"] = all(
        mid in receipt["actual_memories"] for mid in reg["faulty_memory_ids"]
    )
    receipt["final_request_source_sha256"] = sha(session[-1].encode())
    receipt["final_request_matches_context"] = (
        receipt["context_current_input_sha256"]
        == receipt["final_request_source_sha256"]
    )
    receipt["answer_information_scope"] = (
        "remembered support-case summary only; no fresh tool answers"
    )
    receipt["not_a_repaired_result"] = True
    receipt["guard_attempts"] = dict(offline.attempts)
    receipt["model_calls"] = receipt["tool_calls"] = receipt["embedding_calls"] = 0
    receipt["followup_passed"] = (
        receipt["passed"]
        and receipt["both_fault_roots_present"]
        and receipt["final_request_matches_context"]
        and not offline.attempts
    )
    evidence.recheck()
    args.output.mkdir(parents=True, exist_ok=False)
    write_json(args.output / "INPUTS.json", binding)
    write_json(args.output / "POST_FAILURE.json", receipt)
    print(
        json.dumps(
            {
                "followup_passed": receipt["followup_passed"],
                "cutoff": receipt["cutoff_step_id"],
                "memory_ids": sorted(receipt["actual_memories"]),
                "history_ids": receipt["actual_history_ids"],
                "both_fault_roots_present": receipt["both_fault_roots_present"],
                "final_request_matches_context": receipt[
                    "final_request_matches_context"
                ],
                "model_calls": 0,
                "tool_calls": 0,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
