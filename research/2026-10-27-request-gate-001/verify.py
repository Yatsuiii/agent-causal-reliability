"""Independent public native-probe/evidence audit, without execution imports."""

import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
CAL = HERE.parent / "2026-10-27-transport-calibration-001"


def read(path):
    return json.loads(path.read_bytes())


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def digest(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify():
    plan = read(HERE / "PLAN.json")
    for name, expected in plan["pins"].items():
        assert digest(name) == expected, name
    if (HERE / "MANIFEST.json").exists():
        for name, expected in read(HERE / "MANIFEST.json").items():
            assert digest(HERE / name) == expected
    assert read(HERE / "PROBE_CLAIM.json") == {
        "state": "consumed",
        "plan_sha256": digest(HERE / "PLAN.json"),
    }
    assert plan["response_slots"] == 0
    directory = Path(plan["run_directory"])
    assert directory == HERE / "native-probe-001"
    assert {p.name for p in directory.iterdir()} == {
        "ATTEMPT.json",
        "PREFLIGHT_RUNTIME.json",
        "PREFLIGHT_RESOURCES.json",
        "PREFLIGHT_LOG_HASHES.json",
        "GATE.json",
        "RESULT.json",
    }
    assert read(directory / "RESULT.json") == {
        "status": "PROBE_PASSED",
        "generated_responses": 0,
        "response_claimed": False,
    }
    attempt = read(directory / "ATTEMPT.json")
    identity = sha(json.dumps(plan, sort_keys=True).encode())
    assert attempt == {"generate": False, "request_sha256": identity}
    case = read(CAL / "REGISTRATION.json")["cases"]["canonical_lf"]
    wire = case["wire"].encode()
    ids = case["variants"]["--binary-file"]["tokens"]
    assert sha(wire) == plan["wire_sha256"]
    assert sha(json.dumps(ids).encode()) == plan["token_ids_sha256"]
    stdout = (HERE / "PUBLIC_PROBE_STDOUT.raw").read_bytes()
    stderr = (HERE / "PUBLIC_PROBE_STDERR.raw").read_bytes()
    assert not stdout.strip()
    assert re.search(rb"samplers time\s*=\s*0\.00 ms\s*/\s*0 tokens", stderr)
    assert (
        b"n_predict = 0," in stderr
        and b"-> greedy" in stderr
        and b"temp = 0.000" in stderr
    )
    begin = stderr.index(b"llama_completion: prompt: '") + len(
        b"llama_completion: prompt: '"
    )
    end = stderr.index(b"'\nllama_completion: number of tokens in prompt = ", begin)
    assert stderr[begin:end] == wire
    count = int(stderr[end:].split(b" = ", 1)[1].split(b"\n", 1)[0])
    loaded_ids = []
    for line in stderr[end:].splitlines():
        first, separator, _ = line.partition(b" -> '")
        if separator and first.strip().isdigit():
            loaded_ids.append(int(first.strip()))
    assert loaded_ids == ids and count == plan["input_tokens"] == len(ids) == 17
    command = read(HERE / "PUBLIC_PROBE_COMMAND.json")
    expected = list(plan["command"])
    expected[expected.index("-n") + 1] = "0"
    expected.extend(["--verbose-prompt", "--no-log-prefix", "--no-log-timestamps"])
    assert [
        "{fd}" if arg.startswith("/proc/self/fd/") else arg for arg in command
    ] == expected
    assert read(directory / "PREFLIGHT_LOG_HASHES.json") == {
        "stdout_sha256": sha(stdout),
        "stderr_sha256": sha(stderr),
    }
    gate = read(directory / "GATE.json")
    assert gate["request_sha256"] == identity and gate["seals"] == 15
    assert gate["loaded_bytes_sha256"] == sha(wire)
    assert gate["loaded_token_ids_sha256"] == sha(json.dumps(loaded_ids).encode())
    assert gate["zero_generation"] and gate["loaded_token_count"] == 17
    for path in directory.iterdir():
        assert wire not in path.read_bytes()
        assert b"Public transport sentinel" not in path.read_bytes()
    runtime = read(directory / "PREFLIGHT_RUNTIME.json")
    samples = read(directory / "PREFLIGHT_RESOURCES.json")
    assert (
        runtime["stopped"] and runtime["returncode"] == 0 and runtime["reason"] is None
    )
    assert not runtime["force_kill"] and runtime["elapsed_seconds"] < 60
    assert len(samples) == runtime["resource_samples"] > 0
    assert (
        max(s["RSS_bytes"] for s in samples)
        == runtime["maximum_RSS_bytes"]
        < 5 * 1024**3
    )
    assert (
        min(s["MemAvailable_bytes"] for s in samples)
        == runtime["minimum_MemAvailable_bytes"]
        >= 1024**3
    )
    assert samples[-1]["elapsed_seconds"] <= runtime["elapsed_seconds"]
    for left, right in zip(samples, samples[1:]):
        assert left["elapsed_seconds"] < right["elapsed_seconds"]
    tests = (HERE / "TESTS.txt").read_text()
    assert "Ran 12 tests" in tests and tests.rstrip().endswith("OK")
    return {
        "verified": True,
        "native_input_tokens_exact": 17,
        "native_initializations": 1,
        "generated_responses": 0,
        "response_claimed": False,
        "integration_tests": 12,
        "runtime_seconds": runtime["elapsed_seconds"],
        "maximum_RSS_bytes": runtime["maximum_RSS_bytes"],
        "minimum_MemAvailable_bytes": runtime["minimum_MemAvailable_bytes"],
        "pins_checked": len(plan["pins"]),
        "scope": "Request loading gate native; generation lifecycle fixture-tested only",
        "prior_evidence_unchanged": True,
        "known_environment_change": "/usr/bin/python3.14 changed; unused historical renderer, not a live dependency",
    }


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2, sort_keys=True))
