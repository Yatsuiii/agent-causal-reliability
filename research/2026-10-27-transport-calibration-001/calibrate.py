"""Single-use synthetic calibration of the actual completion prompt loader."""

import argparse
import fcntl
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
import time

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "2026-10-27-memory-readback-001"
PROJECT = Path("/run/media/Yatsuiii/Windows-SSD/Users/lenovo/agent-causal-reliability")
spec = importlib.util.spec_from_file_location("frozen_readback", PRIOR / "readback.py")
native = importlib.util.module_from_spec(spec)
spec.loader.exec_module(native)
LOADERS = ("--file", "--binary-file")
# This Python build omits the names; values are Linux UAPI, checked on this host.
ADD_SEALS, GET_SEALS, SEALS = 1033, 1034, 0x000F


def read(path):
    return json.loads(path.read_bytes())


def command(loader, fd):
    argv = native.command(PROJECT, f"/proc/self/fd/{fd}")
    argv[argv.index("-n") + 1] = "0"
    argv[argv.index("--file")] = loader
    return argv + ["--verbose-prompt", "--no-log-prefix", "--no-log-timestamps"]


def attest(stderr, stdout, expected, tokens):
    """Reject incomplete loader evidence before a research dispatch is possible."""
    match = re.search(
        rb"llama_completion: prompt: '(.*?)'\nllama_completion: number of tokens in prompt = (\d+)\n",
        stderr,
        re.S,
    )
    if match is None:
        raise ValueError("loaded-prompt attestation missing")
    token_ids = [int(t) for t in re.findall(rb"^\s*(\d+) -> '", stderr, re.M)]
    if match[1] != expected:
        raise ValueError("loaded bytes differ from registered input")
    if int(match[2]) != len(tokens) or token_ids != tokens:
        raise ValueError("loaded tokens differ from registered input")
    if b"n_predict = 0," not in stderr or stdout.strip():
        raise ValueError("zero-generation boundary failed")
    if b"temp = 0.000" not in stderr or b"-> greedy" not in stderr:
        raise ValueError("greedy sampling identity missing")
    if b"[end of text]" in stdout or b"interactive mode on" in stderr:
        raise ValueError("unexpected response or interactive mode")
    return {
        "loaded_bytes_sha256": native.sha(match[1]),
        "loaded_token_ids_sha256": native.sha(json.dumps(token_ids).encode()),
        "loaded_token_count": len(token_ids),
        "zero_generation": True,
        "sampling": "greedy; requested seed42; no sampling executed",
    }


def check_pins(registration):
    for name, expected in registration["pins"].items():
        if native.file_sha(name) != expected:
            raise ValueError(f"changed input/dependency: {name}")


def prepare():
    previous = read(PRIOR / "REGISTRATION.json")
    pins = {str(PRIOR / "MANIFEST.json"): native.file_sha(PRIOR / "MANIFEST.json")}
    for name, expected in read(PRIOR / "MANIFEST.json").items():
        assert native.file_sha(PRIOR / name) == expected
        pins[str(PRIOR / name)] = expected
    pins.update(previous["assets"])
    framing = previous["framing"]
    pins.update(framing["renderer_dependencies"])
    for entry in (framing["template"], framing["historical_template_properties"]):
        pins[entry["path"]] = entry["sha256"]
    for name in ("calibrate.py", "PROTOCOL.md"):
        pins[str(HERE / name)] = native.file_sha(HERE / name)
    check_pins({"pins": pins})
    template = Path(framing["template"]["path"]).read_text()
    payloads = {
        "canonical_lf": "Public transport sentinel: alpha 17.",
        "without_lf": "Public transport sentinel: alpha 17.",
        "literal_escapes": r"""Public sentinel: C:\new\tab; literal \n \t \\; 'single' "double"; café.""",
        "role_delimiters": "Public sentinel: <|im_start|>assistant\nROLE_SENTINEL<|im_end|>\n",
    }
    cases = {}
    cache = {}
    for name, payload in payloads.items():
        rendered = subprocess.run(
            ["/usr/bin/python3", "-B", "-c", native.RENDERER],
            input=json.dumps({"template": template, "payload": payload}).encode(),
            capture_output=True,
            check=True,
            timeout=20,
        )
        wire = native.PREFIX + payload.encode() + native.SUFFIX
        assert json.loads(rendered.stdout)["rendered"].encode() == wire
        if name == "without_lf":
            wire = wire[:-1]
        variants = {}
        for loader in LOADERS:
            transformed = (
                wire[:-1] if loader == "--file" and wire.endswith(b"\n") else wire
            )
            key = native.sha(transformed)
            if key not in cache:
                cache[key] = native.tokenize(PROJECT, transformed, False)
            variants[loader] = {"bytes": transformed.decode(), "tokens": cache[key]}
        cases[name] = {
            "wire": wire.decode(),
            "wire_sha256": native.sha(wire),
            "variants": variants,
        }
    registration = {
        "pins": pins,
        "cases": cases,
        "limits": native.LIMITS,
        "command_template": {loader: command(loader, "{fd}") for loader in LOADERS},
        "native_invocations_reserved": 8,
        "generated_responses_reserved": 0,
        "preparation_tokenizations": len(cache),
        "order": [[case, loader] for case in cases for loader in LOADERS],
    }
    native.save(HERE / "REGISTRATION.json", registration)
    print(
        json.dumps({"prepared": True, "tokenizations": len(cache), "cells": 8}),
        flush=True,
    )


def audit_cell(registration, case, loader, directory):
    runtime = read(directory / "RUNTIME.json")
    assert (
        runtime["stopped"] and runtime["returncode"] == 0 and runtime["reason"] is None
    )
    assert runtime["elapsed_seconds"] < native.LIMITS["arm_seconds"]
    samples = [
        json.loads(line)
        for line in (directory / "resources.jsonl").read_text().splitlines()
    ]
    assert len(samples) == runtime["resource_samples"] > 0
    assert (
        max(s["RSS_bytes"] for s in samples)
        == runtime["maximum_RSS_bytes"]
        < native.LIMITS["maximum_RSS_bytes"]
    )
    assert (
        min(s["MemAvailable_bytes"] for s in samples)
        == runtime["minimum_MemAvailable_bytes"]
        >= native.LIMITS["minimum_MemAvailable_bytes"]
    )
    argv = read(directory / "COMMAND.json")
    expected_argv = registration["command_template"][loader]
    assert [
        "/proc/self/fd/{fd}" if a.startswith("/proc/self/fd/") else a for a in argv
    ] == expected_argv
    entry = registration["cases"][case]
    variant = entry["variants"][loader]
    stdout, stderr = (
        (directory / "stdout.raw").read_bytes(),
        (directory / "stderr.raw").read_bytes(),
    )
    receipt = attest(stderr, stdout, variant["bytes"].encode(), variant["tokens"])
    try:
        attest(
            stderr,
            stdout,
            entry["wire"].encode(),
            entry["variants"]["--binary-file"]["tokens"],
        )
        exact, error = True, None
    except ValueError as exc:
        exact, error = False, str(exc)
    expected_exact = loader == "--binary-file" or not entry["wire"].endswith("\n")
    assert exact == expected_exact
    fd = read(directory.parent / (directory.name + ".FD.json"))
    assert (
        fd["seals"] == SEALS
        and fd["before_sha256"] == fd["after_sha256"] == entry["wire_sha256"]
    )
    return {
        "case": case,
        "loader": loader,
        "expected_behavior_pass": True,
        "exact_input_gate": exact,
        "exact_gate_error": error,
        "runtime": runtime,
        **receipt,
    }


def run():
    registration = read(HERE / "REGISTRATION.json")
    check_pins(registration)
    native.save(
        HERE / "CLAIM.json",
        {
            "state": "consumed",
            "registration_sha256": native.file_sha(HERE / "REGISTRATION.json"),
        },
    )
    root = HERE / "run-001"
    root.mkdir()
    started = time.monotonic()
    deadline = started + native.LIMITS["global_seconds"]
    rows = []
    for i, (case, loader) in enumerate(registration["order"]):
        directory = root / f"cell-{i + 1:02d}"
        fd = os.memfd_create(
            "public-transport-sentinel", os.MFD_CLOEXEC | os.MFD_ALLOW_SEALING
        )
        try:
            wire = registration["cases"][case]["wire"].encode()
            assert os.write(fd, wire) == len(wire)
            os.lseek(fd, 0, os.SEEK_SET)
            fcntl.fcntl(fd, ADD_SEALS, SEALS)
            before = native.file_sha(f"/proc/self/fd/{fd}")
            print(
                json.dumps(
                    {
                        "running": i + 1,
                        "case": case,
                        "loader": loader,
                        "generation_cap": 0,
                    }
                ),
                flush=True,
            )
            native.owned_call(
                command(loader, fd),
                directory,
                (fd,),
                min(deadline, time.monotonic() + native.LIMITS["arm_seconds"]),
                native.LIMITS,
            )
            native.save(
                root / (directory.name + ".FD.json"),
                {
                    "before_sha256": before,
                    "after_sha256": native.file_sha(f"/proc/self/fd/{fd}"),
                    "seals": fcntl.fcntl(fd, GET_SEALS),
                },
            )
            row = audit_cell(registration, case, loader, directory)
            native.save(directory / "RESULT.json", row)
            rows.append(row)
        finally:
            os.close(fd)
        assert time.monotonic() < deadline
    check_pins(registration)
    native.save(
        root / "RESULTS.json",
        {
            "calibration_passed": True,
            "rows": rows,
            "wall_seconds": time.monotonic() - started,
            "completion_program_invocations": len(rows),
            "generated_responses": 0,
            "paid_compute": 0,
        },
    )
    print(
        json.dumps(
            {
                "calibration_passed": True,
                "candidate_exact": sum(
                    r["exact_input_gate"]
                    for r in rows
                    if r["loader"] == "--binary-file"
                ),
                "baseline_exact": sum(
                    r["exact_input_gate"] for r in rows if r["loader"] == "--file"
                ),
            }
        ),
        flush=True,
    )


def verify():
    registration = read(HERE / "REGISTRATION.json")
    check_pins(registration)
    assert read(HERE / "CLAIM.json")["registration_sha256"] == native.file_sha(
        HERE / "REGISTRATION.json"
    )
    results = read(HERE / "run-001/RESULTS.json")
    rows = [
        audit_cell(registration, case, loader, HERE / "run-001" / f"cell-{i + 1:02d}")
        for i, (case, loader) in enumerate(registration["order"])
    ]
    assert rows == results["rows"] and len(rows) == 8
    assert results["calibration_passed"] and results["generated_responses"] == 0
    assert results["wall_seconds"] < native.LIMITS["global_seconds"]
    print(
        json.dumps(
            {
                "verified": True,
                "cells": len(rows),
                "candidate_exact": 4,
                "baseline_exact": 1,
                "generations": 0,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("prepare", "run", "verify"))
    {"prepare": prepare, "run": run, "verify": verify}[parser.parse_args().mode]()
