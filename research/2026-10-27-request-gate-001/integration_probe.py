"""Freeze and validate one public sentinel through the integrated request gate."""

import argparse
import json
from pathlib import Path
import sys

import request_gate as gate

HERE = Path(__file__).resolve().parent


def prepare():
    calibration = json.loads((gate.CALIBRATION / "REGISTRATION.json").read_bytes())
    pins = dict(calibration["pins"])
    origin = json.loads((gate.calibration.PRIOR / "REGISTRATION.json").read_bytes())
    for name in origin["framing"]["renderer_dependencies"]:
        pins.pop(name, None)
    interpreter = str(Path(sys.executable).resolve())
    pins[interpreter] = gate.native.file_sha(interpreter)
    pins[str(gate.CALIBRATION / "MANIFEST.json")] = gate.native.file_sha(
        gate.CALIBRATION / "MANIFEST.json"
    )
    for name, expected in json.loads(
        (gate.CALIBRATION / "MANIFEST.json").read_bytes()
    ).items():
        assert gate.native.file_sha(gate.CALIBRATION / name) == expected
        pins[str(gate.CALIBRATION / name)] = expected
    for name in (
        "request_gate.py",
        "test_request_gate.py",
        "integration_probe.py",
        "PROTOCOL.md",
    ):
        pins[str(HERE / name)] = gate.native.file_sha(HERE / name)
    case = calibration["cases"]["canonical_lf"]
    ids = case["variants"]["--binary-file"]["tokens"]
    command = gate.native.command(gate.calibration.PROJECT, "{fd}")
    command[command.index("--file")] = "--binary-file"
    plan = {
        "schema": "request-gate-v1",
        "pins": pins,
        "wire_sha256": case["wire_sha256"],
        "token_ids_sha256": gate.native.sha(json.dumps(ids).encode()),
        "input_tokens": len(ids),
        "output_tokens": 512,
        "command": command,
        "run_directory": str(HERE / "native-probe-001"),
        "response_slots": 0,
        "rendering_provenance": "Frozen calibration sentinel; renderer not executed in this integration",
    }
    gate._pins(plan)
    gate.native.save(HERE / "PLAN.json", plan)
    print(
        json.dumps(
            {
                "prepared": True,
                "pins": len(pins),
                "native_probes_reserved": 1,
                "responses_reserved": 0,
            }
        )
    )


def run():
    plan = json.loads((HERE / "PLAN.json").read_bytes())
    gate._pins(plan)
    gate.native.save(
        HERE / "PROBE_CLAIM.json",
        {"state": "consumed", "plan_sha256": gate.native.file_sha(HERE / "PLAN.json")},
    )
    case = json.loads((gate.CALIBRATION / "REGISTRATION.json").read_bytes())["cases"][
        "canonical_lf"
    ]
    wire = case["wire"].encode()
    ids = case["variants"]["--binary-file"]["tokens"]
    original = gate._capture
    calls = 0

    def retain_public_probe(argv, fd, deadline):
        nonlocal calls
        calls += 1
        if calls != 1 or argv[argv.index("-n") + 1] != "0":
            raise ValueError("validation allows one zero-generation capture only")
        result = original(argv, fd, deadline)
        (HERE / "PUBLIC_PROBE_STDOUT.raw").write_bytes(result[0])
        (HERE / "PUBLIC_PROBE_STDERR.raw").write_bytes(result[1])
        gate.native.save(HERE / "PUBLIC_PROBE_COMMAND.json", argv)
        return result

    # Public synthetic observability only; capture/guard behavior is unchanged.
    gate._capture = retain_public_probe
    try:
        gate.run_request(plan, wire, ids, Path(plan["run_directory"]))
    finally:
        gate._capture = original
    print(
        json.dumps(
            {
                "probe_passed": True,
                "native_initializations": calls,
                "generated_responses": 0,
                "response_claimed": False,
            }
        )
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("prepare", "run"))
    {"prepare": prepare, "run": run}[parser.parse_args().mode]()
