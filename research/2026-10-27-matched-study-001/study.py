"""Finite two-arm assisted-readback study with one shared parent deadline."""

import argparse
from decimal import Decimal
import json
from pathlib import Path
import time
import uuid

import case
import request_gate as gate

HERE = Path(__file__).resolve().parent
native = gate.native
ORDER = ["before", "after"]


def read(path):
    return json.loads(Path(path).read_bytes())


def money_equal(left, right):
    return left is not None and Decimal(str(left)) == Decimal(str(right))


def assess(value, arm, context, visible):
    if type(value) is not dict or set(value) != {
        "order_status",
        "order_total",
        "evidence_memory_ids",
    }:
        raise ValueError("schema fields")
    if value["order_status"] is not None and type(value["order_status"]) is not str:
        raise ValueError("status type")
    if value["order_total"] is not None and (
        type(value["order_total"]) not in (int, float)
        or not Decimal(str(value["order_total"])).is_finite()
    ):
        raise ValueError("total type")
    citations = value["evidence_memory_ids"]
    if (
        type(citations) is not list
        or not all(type(i) is str for i in citations)
        or len(set(citations)) != len(citations)
        or not set(citations) <= set(visible)
    ):
        raise ValueError("citation shape/visibility")

    def compare(expected):
        return {
            "order_status": value["order_status"] == expected["order_status"],
            "order_total": money_equal(value["order_total"], expected["order_total"]),
        }

    return {
        "schema_pass": True,
        "response": value,
        "source_truth": compare(context["truth"]),
        "memory_faithfulness": compare(context["displayed_values"][arm]),
        "support_ids": {
            k: v in citations for k, v in context["support_ids"][arm].items()
        },
        "abstentions": [k for k in context["truth"] if value[k] is None],
    }


def parse_response(raw):
    if not raw.rstrip().endswith(b" [end of text]"):
        raise ValueError("missing EOG")

    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("duplicate JSON key")
            result[key] = value
        return result

    def invalid_constant(_):
        raise ValueError("nonfinite JSON number")

    return json.loads(
        raw[: raw.rfind(b" [end of text]")],
        object_pairs_hook=unique,
        parse_constant=invalid_constant,
    )


def prepare_inputs():
    payloads, summaries, context = case.materialize()
    assert context == read(HERE / "SOURCE_CHECK.json")
    # The helper independently renders Jinja and tokenizes the exact complete wire.
    wires, framing = native.input_binding(case.PROJECT, payloads, summaries)
    token_ids = {arm: native.tokenize(case.PROJECT, wires[arm], False) for arm in ORDER}
    for arm in ORDER:
        assert (
            native.sha(json.dumps(token_ids[arm]).encode())
            == summaries[arm]["wire_token_ids_sha256"]
        )
    return wires, token_ids, summaries, context, framing


def prepare():
    wires, ids, summaries, context, framing = prepare_inputs()
    prior = HERE.parent / "2026-10-27-request-gate-001"
    pins = dict(read(prior / "PLAN.json")["pins"])
    for directory in (prior,):
        pins[str(directory / "MANIFEST.json")] = native.file_sha(
            directory / "MANIFEST.json"
        )
        for name, expected in read(directory / "MANIFEST.json").items():
            assert native.file_sha(directory / name) == expected
            pins[str(directory / name)] = expected
    pins.update(framing["renderer_dependencies"])
    for item in (framing["template"], framing["historical_template_properties"]):
        pins[item["path"]] = item["sha256"]
    repo = case.PROJECT / "external/reading-010-memory-rollback"
    for name, item in context["source_pins"].items():
        pins[str(repo / name)] = item["sha256"]
    pins.update(read(HERE / "EXPOSURE.json")["pins"])
    for path in sorted(HERE.iterdir()):
        if path.is_file() and path.suffix in (".py", ".md", ".json"):
            pins[str(path)] = native.file_sha(path)
    plans = {}
    for arm in ORDER:
        command = native.command(case.PROJECT, "{fd}")
        command[command.index("--file")] = "--binary-file"
        plans[arm] = {
            "schema": "request-gate-v2",
            "pins": pins,
            "command": command,
            "wire_sha256": summaries[arm]["wire_sha256"],
            "token_ids_sha256": summaries[arm]["wire_token_ids_sha256"],
            "input_tokens": len(ids[arm]),
            "output_tokens": 512,
            "run_directory": str(HERE / "run-001" / arm),
            "response_slots": 1,
        }
        gate._pins(plans[arm])
    native.save(
        HERE / "REGISTRATION.json",
        {
            "registration_id": uuid.uuid4().hex,
            "schema": "matched-study-v1",
            "order": ORDER,
            "output_directory": str(HERE / "run-001"),
            "claim_path": str(HERE / "STUDY_CLAIM.json"),
            "plans": plans,
            "inputs": summaries,
            "context": context,
            "framing": framing,
            "limits": {
                "native_operation_seconds": 60,
                "total_seconds": 180,
                "output_tokens_per_arm": 512,
                "max_native_initializations": 4,
                "max_responses": 2,
            },
            "baseline_primary": "primary_v3",
            "paid_compute": 0,
        },
    )
    print(
        json.dumps(
            {
                "registered": True,
                "case": context["case_id"],
                "arms": summaries,
                "baseline": {
                    arm: context["baselines"][arm]["primary_v3"]["response"]
                    for arm in ORDER
                },
            },
            indent=2,
        ),
        flush=True,
    )


def dispatch(reg, wires, ids, started):
    deadline = started + reg["limits"]["total_seconds"]
    if time.monotonic() >= deadline:
        raise ValueError("parent budget expired before claim")
    output = Path(reg["output_directory"])
    gate._claim(
        Path(reg["claim_path"]), native.sha(json.dumps(reg, sort_keys=True).encode())
    )
    output.mkdir(exist_ok=False)
    native.save(
        output / "START.json",
        {
            "parent_started_monotonic": started,
            "parent_deadline_monotonic": deadline,
            "order": ORDER,
        },
    )
    outcomes = {}
    stop = None
    for arm in ORDER:
        if stop or time.monotonic() >= deadline:
            outcomes[arm] = {
                "status": "UNEXECUTED",
                "reason": stop or "parent deadline",
            }
            continue
        print(
            json.dumps(
                {"dispatching": arm, "input_tokens": len(ids[arm]), "output_cap": 512}
            ),
            flush=True,
        )
        try:
            gate.run_request(
                reg["plans"][arm],
                wires[arm],
                ids[arm],
                output / arm,
                generate=True,
                parent_deadline=deadline,
            )
            value = parse_response((output / arm / "stdout.raw").read_bytes())
            score = assess(value, arm, reg["context"], reg["inputs"][arm]["active_ids"])
            outcomes[arm] = {"status": "ADMITTED", "score": score}
            native.save(output / (arm + ".SCORE.json"), score)
        except Exception as error:
            outcomes[arm] = {
                "status": "FAILED",
                "error_type": type(error).__name__,
                "response_claimed": (output / arm / "RESPONSE_CLAIM.json").exists(),
            }
            stop = "prior arm failed"
    post_error = None
    try:
        gate._pins(reg["plans"]["before"])
    except Exception as error:
        post_error = type(error).__name__
    elapsed = time.monotonic() - started
    both = all(outcomes[arm]["status"] == "ADMITTED" for arm in ORDER)
    corrected = outcomes["after"].get("score", {})
    passed = (
        both
        and all(corrected.get("source_truth", {}).values())
        and len(corrected.get("source_truth", {})) == 2
        and all(corrected.get("support_ids", {}).values())
        and post_error is None
        and elapsed <= reg["limits"]["total_seconds"]
    )
    native.save(
        output / "RESULTS.json",
        {
            "passed": passed,
            "outcomes": outcomes,
            "wall_seconds": elapsed,
            "parent_deadline_pass": elapsed <= reg["limits"]["total_seconds"],
            "post_binding_error": post_error,
            "native_initializations": sum(
                (output / arm / name).exists()
                for arm in ORDER
                for name in ("PREFLIGHT_RUNTIME.json", "RUNTIME.json")
            ),
            "response_claims": sum(
                (output / arm / "RESPONSE_CLAIM.json").exists() for arm in ORDER
            ),
            "paid_compute": 0,
            "verdict": "SCOPED_READBACK_FEASIBILITY_ONLY"
            if passed
            else "SHELVE_TESTED_CONFIGURATION",
        },
    )
    print(json.dumps(read(output / "RESULTS.json"), indent=2), flush=True)


def execute():
    started = time.monotonic()
    reg = read(HERE / "REGISTRATION.json")
    assert reg["schema"] == "matched-study-v1" and reg["order"] == ORDER
    assert reg["limits"] == {
        "native_operation_seconds": 60,
        "total_seconds": 180,
        "output_tokens_per_arm": 512,
        "max_native_initializations": 4,
        "max_responses": 2,
    }
    gate._pins(reg["plans"]["before"])
    wires, ids, summaries, context, framing = prepare_inputs()
    assert (
        summaries == reg["inputs"]
        and context == reg["context"]
        and framing == reg["framing"]
    )
    dispatch(reg, wires, ids, started)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("prepare", "execute"))
    {"prepare": prepare, "execute": execute}[parser.parse_args().mode]()
