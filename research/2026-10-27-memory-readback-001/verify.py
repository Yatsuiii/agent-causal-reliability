"""Audit retained attempts and the loader discrepancy; never generate a response."""

import hashlib
import json
from pathlib import Path
import re


HERE = Path(__file__).resolve().parent
PROJECT = Path("/run/media/Yatsuiii/Windows-SSD/Users/lenovo/agent-causal-reliability")


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read(relative):
    return json.loads((HERE / relative).read_bytes())


def unique(pairs):
    result = {}
    for key, value in pairs:
        assert key not in result, "duplicate JSON key"
        result[key] = value
    return result


def verify():
    registered = read("REGISTRATION.json")
    for name, expected in registered["implementation"].items():
        assert digest(HERE / name) == expected, name
    claim = read("CLAIM.json")
    assert claim["registration_id"] == registered["registration_id"]
    assert claim["registration_sha256"] == digest(HERE / "REGISTRATION.json")
    assert claim["state"] == "consumed"
    for name, expected in read("POST_RUN_FREEZE.json").items():
        assert digest(HERE / name) == expected, name
    manifest = HERE / "MANIFEST.json"
    if manifest.exists():
        for name, expected in read("MANIFEST.json").items():
            assert digest(HERE / name) == expected, name
    for name, expected in registered["assets"].items():
        assert digest(Path(name)) == expected, name
    source = registered["evaluator"]["source_binding"]
    for name, expected in source["source_pins"].items():
        assert (
            digest(PROJECT / "external/reading-010-memory-rollback" / name)
            == expected["sha256"]
        ), name
    framing = registered["framing"]
    for item in (framing["template"], framing["historical_template_properties"]):
        assert digest(Path(item["path"])) == item["sha256"]
    for name, expected in framing["renderer_dependencies"].items():
        assert digest(Path(name)) == expected
    results = read("run-001/RESULTS.json")
    assert results["native_model_loads"] == 2
    assert results["assets_unchanged"] and results["paid_compute"] == 0
    assert results["wall_seconds"] < registered["limits"]["global_seconds"]
    observations = {}
    for arm in registered["arm_order"]:
        run = HERE / "run-001" / arm
        result = read(f"run-001/{arm}.RESULT.json")
        assert result == results["arms"][arm]
        assert result["status"] == "FAILED"
        assert result["scoring"]["error"] == "AssertionError: prefill usage mismatch"
        assert not result["scoring"]["transport_pass"]
        assert result["scoring"]["field_truth"] is None
        reservation = read(f"run-001/{arm}.RESERVATION.json")
        assert reservation["state"] == "consumed"
        assert reservation["input_sha256"] == registered["arms"][arm]["wire_sha256"]
        argv = read(f"run-001/{arm}/COMMAND.json")
        assert argv[-2] == "--file" and argv[-1].startswith("/proc/self/fd/")
        assert argv[:-1] == registered["command_template"][:-1]
        runtime = read(f"run-001/{arm}/RUNTIME.json")
        assert runtime == result["runtime"]
        assert runtime["returncode"] == 0 and runtime["stopped"]
        assert runtime["reason"] is None and not runtime["force_kill"]
        assert runtime["elapsed_seconds"] < registered["limits"]["arm_seconds"]
        samples = [
            json.loads(line)
            for line in (run / "resources.jsonl").read_text().splitlines()
        ]
        assert len(samples) == runtime["resource_samples"] > 0
        assert max(s["RSS_bytes"] for s in samples) == runtime["maximum_RSS_bytes"]
        assert (
            min(s["MemAvailable_bytes"] for s in samples)
            == runtime["minimum_MemAvailable_bytes"]
        )
        assert runtime["maximum_RSS_bytes"] < registered["limits"]["maximum_RSS_bytes"]
        assert (
            runtime["minimum_MemAvailable_bytes"]
            >= registered["limits"]["minimum_MemAvailable_bytes"]
        )
        assert all(
            a["elapsed_seconds"] < b["elapsed_seconds"]
            for a, b in zip(samples, samples[1:])
        )
        assert samples[-1]["elapsed_seconds"] <= runtime["elapsed_seconds"]
        stdout = (run / "stdout.raw").read_bytes()
        trailer = b" [end of text]"
        assert stdout.rstrip().endswith(trailer)
        response = json.loads(stdout[: stdout.rfind(trailer)], object_pairs_hook=unique)
        assert set(response) == {
            "order_status",
            "refund_window_days",
            "evidence_memory_ids",
        }
        assert type(response["order_status"]) is str
        assert type(response["refund_window_days"]) is int
        citations = response["evidence_memory_ids"]
        assert type(citations) is list and len(citations) == len(set(citations))
        assert set(citations) <= set(registered["arms"][arm]["active_ids"])
        stderr = (run / "stderr.raw").read_bytes()
        prompt = int(re.search(rb"prompt eval time\s*=.*?/\s*(\d+) tokens", stderr)[1])
        decoded = int(
            re.search(rb"(?<!prompt )eval time\s*=.*?/\s*(\d+) runs", stderr)[1]
        )
        assert prompt == registered["arms"][arm]["input_tokens"] - 1
        assert 0 < decoded <= registered["limits"]["output_tokens"]
        truth = registered["evaluator"]["truth"]
        observations[arm] = {
            "admitted": False,
            "label": "POST_HOC_EXPLORATORY_ONLY",
            "response": response,
            "source_truth_fields": {k: response[k] == v for k, v in truth.items()},
            "displayed_memory_fields": {
                k: response[k] == v
                for k, v in registered["evaluator"]["displayed_values"][arm].items()
            },
            "support_ids": {
                k: v in citations
                for k, v in registered["evaluator"]["support_ids"][arm].items()
            },
            "registered_input_tokens": registered["arms"][arm]["input_tokens"],
            "runtime_prompt_tokens": prompt,
            "runtime_decode_runs": decoded,
            "requested_seed": 42,
            "logged_sampler_seed": int(re.search(rb"sampler seed:\s*(\d+)", stderr)[1]),
        }
    # Import only the sealed reconstruction/tokenizer helpers. No execute/main call.
    import readback

    payloads, summaries, _ = readback.reconstruct(PROJECT)
    for arm, payload in payloads.items():
        assert (
            summaries[arm]["payload_sha256"]
            == registered["arms"][arm]["payload_sha256"]
        )
        wire = readback.PREFIX + payload + readback.SUFFIX
        assert (
            hashlib.sha256(wire).hexdigest() == registered["arms"][arm]["wire_sha256"]
        )
        # The pinned CLI --file parser removes precisely one final LF.
        assert wire.endswith(b"\n")
        trimmed = wire[:-1]
        ids = readback.tokenize(PROJECT, trimmed, False)
        assert len(ids) == observations[arm]["runtime_prompt_tokens"]
        observations[arm]["loader_transformed_wire_sha256"] = hashlib.sha256(
            trimmed
        ).hexdigest()
        observations[arm]["loader_transformed_token_ids_sha256"] = hashlib.sha256(
            json.dumps(ids).encode()
        ).hexdigest()
    return {
        "verification_passed": True,
        "registered_gate_passes": 0,
        "attempts": 2,
        "additional_native_generations": 0,
        "post_hoc_tokenizations": 2,
        "source_files_checked": len(source["source_pins"]),
        "runtime_assets_checked": len(registered["assets"]),
        "cause": "CLI --file removes final LF; model input differs from registered template wire",
        "observations": observations,
    }


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2, sort_keys=True))
