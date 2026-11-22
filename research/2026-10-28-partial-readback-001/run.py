"""Single-use matched partial/complete fresh readback on the sealed native gate."""

import argparse
import json
from pathlib import Path
import time

import read_case as case
import request_gate as gate

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "2026-10-28-memory-selection-diagnostic-001"
LINEAGE = HERE.parent / "2026-10-28-partial-proposal-witness-001"
native = gate.native


def read(path):
    return json.loads(Path(path).read_bytes())


def version(value):
    return native.sha(json.dumps(value, sort_keys=True, ensure_ascii=False).encode())


def prepare_inputs():
    users, payloads, reference, baselines = case.materialize()
    proof = reference.pop("native_hashes")
    reference["native_stable_hashes"] = {
        key: item["stable"] for key, item in proof.items()
    }
    summaries = {
        key: {
            "payload_sha256": native.sha(payloads[key]),
            "active_records_sha256": version(users[key]["records"]),
            "active_records": len(users[key]["records"]),
            "question_sha256": native.sha(users[key]["question"].encode()),
        }
        for key in case.ORDER
    }
    wires, framing = native.input_binding(case.PROJECT, payloads, summaries)
    ids = {key: native.tokenize(case.PROJECT, wires[key], False) for key in case.ORDER}
    for key in case.ORDER:
        assert (
            native.sha(json.dumps(ids[key]).encode())
            == summaries[key]["wire_token_ids_sha256"]
        )
    return users, wires, ids, summaries, reference, baselines, framing, proof


def prepare():
    assert native.file_sha(HERE / "request_gate.py") == native.file_sha(
        PRIOR / "request_gate.py"
    )
    users, wires, ids, summaries, reference, baselines, framing, proof = (
        prepare_inputs()
    )
    native.save(HERE / "PREPARATION_NATIVE_PROOF.json", proof)
    pins = dict(read(PRIOR / "REGISTRATION.json")["plans"]["faulty"]["pins"])
    for directory in (PRIOR, LINEAGE):
        pins[str(directory / "MANIFEST.json")] = native.file_sha(
            directory / "MANIFEST.json"
        )
        for name, want in read(directory / "MANIFEST.json").items():
            assert native.file_sha(directory / name) == want
            pins[str(directory / name)] = want
    pins.update(framing["renderer_dependencies"])
    for name in ("template", "historical_template_properties"):
        item = framing[name]
        pins[item["path"]] = item["sha256"]
    for path in case.SOURCE_FILES:
        current = native.file_sha(path)
        assert str(path) not in pins or pins[str(path)] == current
        pins[str(path)] = current
    for path in sorted(HERE.iterdir()):
        if path.is_file():
            pins[str(path)] = native.file_sha(path)
    plans = {}
    for key in case.ORDER:
        command = native.command(case.PROJECT, "{fd}")
        command[command.index("--file")] = "--binary-file"
        plans[key] = {
            "schema": "request-gate-v2",
            "pins": pins,
            "command": command,
            "wire_sha256": summaries[key]["wire_sha256"],
            "token_ids_sha256": summaries[key]["wire_token_ids_sha256"],
            "input_tokens": len(ids[key]),
            "output_tokens": 512,
            "run_directory": str(HERE / "run-001" / key),
            "response_slots": 1,
        }
        gate._pins(plans[key])
    native.save(
        HERE / "REGISTRATION.json",
        {
            "schema": "paired-partial-readback-v1",
            "order": list(case.ORDER),
            "plans": plans,
            "inputs": summaries,
            "reference": reference,
            "baselines": baselines,
            "framing": framing,
            "limits": {
                "total_seconds": 180,
                "native_operation_seconds": 60,
                "max_native_initializations": 4,
                "max_responses": 2,
                "output_tokens_per_cell": 512,
                "preparation_vocabulary_calls": 6,
                "execution_vocabulary_calls_reserved": 6,
            },
            "model": "Qwen3-4B-Instruct-2507-Q4_K_M",
            "paid_usd": 0,
            "source_history_only": False,
            "actor_source_history_or_labels": False,
            "native_memory_updates_per_materialization": 2,
            "native_stores_per_materialization": 3,
        },
    )
    print(
        json.dumps(
            {
                "prepared": True,
                "input_tokens": {k: len(ids[k]) for k in case.ORDER},
                "narrow_reader_baselines": baselines,
                "pins": len(pins),
                "native_responses_reserved": 2,
            },
            indent=2,
        ),
        flush=True,
    )


def execute():
    started = time.monotonic()
    reg = read(HERE / "REGISTRATION.json")
    deadline = started + reg["limits"]["total_seconds"]
    gate._claim(HERE / "STUDY_CLAIM.json", version(reg))
    out = HERE / "run-001"
    out.mkdir(exist_ok=False)
    native.save(
        out / "START.json",
        {"parent_started_monotonic": started, "parent_deadline_monotonic": deadline},
    )
    outcomes = {}
    stop = None
    preparation_complete = False
    try:
        gate._pins(reg["plans"]["partial"])
        users, wires, ids, summaries, reference, baselines, framing, proof = (
            prepare_inputs()
        )
        native.save(out / "NATIVE_PROOF.json", proof)
        assert summaries == reg["inputs"] and reference == reg["reference"]
        assert baselines == reg["baselines"] and framing == reg["framing"]
        preparation_complete = True
        if time.monotonic() >= deadline:
            raise ValueError("parent deadline during reconstruction")
    except Exception as error:
        stop = "input binding failed"
        native.save(
            out / "PREPARATION_FAILURE.json", {"error_type": type(error).__name__}
        )
    for key in reg["order"]:
        if stop or time.monotonic() >= deadline:
            outcomes[key] = {
                "status": "UNEXECUTED",
                "reason": stop or "parent deadline",
            }
            continue
        print(
            json.dumps(
                {"dispatching": key, "input_tokens": len(ids[key]), "output_cap": 512}
            ),
            flush=True,
        )
        try:
            gate.run_request(
                reg["plans"][key],
                wires[key],
                ids[key],
                out / key,
                generate=True,
                parent_deadline=deadline,
            )
            value = case.parse_response((out / key / "stdout.raw").read_bytes())
            score = case.assess(value, users[key], reference)
            outcomes[key] = {"status": "ADMITTED", "score": score}
            native.save(out / (key + ".SCORE.json"), score)
        except Exception as error:
            outcomes[key] = {
                "status": "FAILED",
                "error_type": type(error).__name__,
                "response_claimed": (out / key / "RESPONSE_CLAIM.json").exists(),
            }
            stop = "prior mechanical/runtime/source-binding failure"
    post_error = None
    try:
        gate._pins(reg["plans"]["partial"])
    except Exception as error:
        post_error = type(error).__name__
    elapsed = time.monotonic() - started
    admitted = sum(row["status"] == "ADMITTED" for row in outcomes.values())
    correct = sum(
        row.get("score", {}).get("reference_pass", False) for row in outcomes.values()
    )
    runtime_files = list(out.glob("*/PREFLIGHT_RUNTIME.json")) + list(
        out.glob("*/RUNTIME.json")
    )
    result = {
        "order": reg["order"],
        "outcomes": outcomes,
        "passed": admitted == 2 and elapsed <= 180 and post_error is None,
        "both_reads_match_goal": correct == 2,
        "consequence": case.contrast(outcomes),
        "local_harm_hypothesis_supported": case.contrast(outcomes)
        in ("WRONG_ANSWER_REMOVED", "ANSWERABILITY_RESTORED"),
        "mechanically_admitted_responses": admitted,
        "reference_passes": correct,
        "native_initializations_recorded": len(runtime_files),
        "native_response_claims": len(list(out.glob("*/RESPONSE_CLAIM.json"))),
        "parent_wall_seconds": elapsed,
        "postcheck_error": post_error,
        "input_reconstruction_complete": preparation_complete,
        "preparation_vocabulary_calls": 6,
        "execution_vocabulary_calls": 6
        if preparation_complete
        else "partial; at most6",
        "provider_embedding_tool_calls": 0,
        "native_memory_updates_during_prepare": 2,
        "native_memory_updates_during_execute": 2
        if preparation_complete
        else "partial; at most2",
        "native_store_instances_during_prepare": 3,
        "native_store_instances_during_execute": 3
        if preparation_complete
        else "partial; at most3",
        "paid_usd": 0,
        "scope": "one exposed partial/assisted-complete fresh readback pair; one logical content delta; no full agent/historical replay/generalization/C4 claim",
    }
    assert (
        result["native_initializations_recorded"] <= 4
        and result["native_response_claims"] <= 2
    )
    native.save(out / "RESULTS.json", result)
    print(json.dumps(result, indent=2), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("prepare", "execute"))
    {"prepare": prepare, "execute": execute}[parser.parse_args().mode]()
