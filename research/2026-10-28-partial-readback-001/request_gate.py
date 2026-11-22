"""A bounded request owns its prompt, exact-input gate and single-use response."""

import fcntl
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
CALIBRATION = HERE.parent / "2026-10-27-transport-calibration-001"
spec = importlib.util.spec_from_file_location(
    "sealed_calibration", CALIBRATION / "calibrate.py"
)
calibration = importlib.util.module_from_spec(spec)
spec.loader.exec_module(calibration)
native = calibration.native
LIMITS = native.LIMITS


def _pins(plan):
    required = json.loads((CALIBRATION / "REGISTRATION.json").read_bytes())["pins"]
    origin = json.loads((calibration.PRIOR / "REGISTRATION.json").read_bytes())
    # Rendering is a frozen upstream artifact here, not an executed dependency.
    historical_renderer = origin["framing"]["renderer_dependencies"]
    required = {
        path: value
        for path, value in required.items()
        if path not in historical_renderer
    }
    for path, expected in required.items():
        if plan["pins"].get(path) != expected:
            raise ValueError("missing or changed calibrated dependency identity")
    for path in (
        HERE / "request_gate.py",
        HERE / "PROTOCOL.md",
        Path(sys.executable).resolve(),
    ):
        if str(path) not in plan["pins"]:
            raise ValueError("missing request-boundary implementation identity")
    for path, expected in plan["pins"].items():
        if native.file_sha(path) != expected:
            raise ValueError(f"changed dependency: {path}")


def _arguments(plan, fd, probe):
    argv = list(plan["command"])
    argv[argv.index("--binary-file") + 1] = f"/proc/self/fd/{fd}"
    if probe:
        argv[argv.index("-n") + 1] = "0"
        argv.extend(["--verbose-prompt", "--no-log-prefix", "--no-log-timestamps"])
    return argv


def _capture(argv, fd, deadline):
    """Capture even partial native output in RAM; terminate only this owned child."""
    out = os.memfd_create("request-output", os.MFD_CLOEXEC)
    err = os.memfd_create("request-log", os.MFD_CLOEXEC)
    process = None
    started = time.monotonic()
    samples, reason, forced = [], None, False
    try:
        process = subprocess.Popen(
            argv,
            stdin=subprocess.DEVNULL,
            stdout=out,
            stderr=err,
            pass_fds=(fd,),
            env=native.clean_environment(),
        )
        try:
            while process.poll() is None:
                if time.monotonic() >= deadline:
                    reason = "deadline"
                    break
                if os.fstat(out).st_size + os.fstat(err).st_size > 16 * 1024**2:
                    reason = "capture_limit"
                    break
                try:
                    status = Path(f"/proc/{process.pid}/status").read_text()
                    match = re.search(r"^VmRSS:\s+(\d+) kB", status, re.M)
                    if match:
                        rss = int(match[1]) * 1024
                        available = (
                            int(
                                re.search(
                                    r"^MemAvailable:\s+(\d+) kB",
                                    Path("/proc/meminfo").read_text(),
                                    re.M,
                                )[1]
                            )
                            * 1024
                        )
                        samples.append(
                            {
                                "elapsed_seconds": time.monotonic() - started,
                                "RSS_bytes": rss,
                                "MemAvailable_bytes": available,
                            }
                        )
                        if rss >= LIMITS["maximum_RSS_bytes"]:
                            reason = "RSS_limit"
                            break
                        if available < LIMITS["minimum_MemAvailable_bytes"]:
                            reason = "host_memory_headroom"
                            break
                except FileNotFoundError:
                    if process.poll() is None:
                        raise
                try:
                    process.wait(timeout=0.1)
                except subprocess.TimeoutExpired:
                    pass
        finally:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=LIMITS["termination_grace_seconds"])
                except subprocess.TimeoutExpired:
                    forced = True
                    process.kill()
                    process.wait(timeout=2)
        os.lseek(out, 0, os.SEEK_SET)
        os.lseek(err, 0, os.SEEK_SET)
        stdout = os.read(out, os.fstat(out).st_size)
        stderr = os.read(err, os.fstat(err).st_size)
        runtime = {
            "owned_pid": process.pid,
            "returncode": process.returncode,
            "stopped": process.poll() is not None,
            "reason": reason,
            "force_kill": forced,
            "elapsed_seconds": time.monotonic() - started,
            "resource_samples": len(samples),
            "maximum_RSS_bytes": max((s["RSS_bytes"] for s in samples), default=0),
            "minimum_MemAvailable_bytes": min(
                (s["MemAvailable_bytes"] for s in samples), default=0
            ),
        }
        return stdout, stderr, runtime, samples
    finally:
        os.close(out)
        os.close(err)


def _runtime(receipt):
    if not (
        receipt["returncode"] == 0
        and receipt["stopped"]
        and receipt["reason"] is None
        and receipt["resource_samples"] > 0
        and receipt["elapsed_seconds"] <= LIMITS["arm_seconds"]
        and receipt["maximum_RSS_bytes"] < LIMITS["maximum_RSS_bytes"]
        and receipt["minimum_MemAvailable_bytes"]
        >= LIMITS["minimum_MemAvailable_bytes"]
    ):
        raise ValueError("runtime gate failed")


def _claim(path, identity):
    with path.open("x") as stream:
        json.dump(
            {"state": "consumed", "request_sha256": identity}, stream, sort_keys=True
        )
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    directory_fd = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(directory_fd)
    finally:
        os.close(directory_fd)


def run_request(
    plan, wire, token_ids, directory, *, generate=False, parent_deadline=None
):
    """Probe or execute one frozen request; no reusable admission permit escapes."""
    started = time.monotonic()
    deadline = min(
        started + LIMITS["global_seconds"],
        parent_deadline if parent_deadline is not None else float("inf"),
    )
    if time.monotonic() >= deadline:
        raise ValueError("parent deadline before request")
    if plan["schema"] != "request-gate-v2":
        raise ValueError("unknown request schema")
    if (
        type(wire) is not bytes
        or type(token_ids) is not list
        or not all(type(i) is int and i >= 0 for i in token_ids)
    ):
        raise ValueError("invalid input representation")
    if type(plan["response_slots"]) is not int or plan["response_slots"] not in (0, 1):
        raise ValueError("invalid response reservation")
    if Path(directory).resolve() != Path(plan["run_directory"]).resolve():
        raise ValueError("output directory differs from registered request")
    if generate and plan["response_slots"] != 1:
        raise ValueError("no response slot reserved")
    if (
        native.sha(wire) != plan["wire_sha256"]
        or native.sha(json.dumps(token_ids).encode()) != plan["token_ids_sha256"]
        or len(token_ids) != plan["input_tokens"]
    ):
        raise ValueError("input identity mismatch")
    if type(plan["output_tokens"]) is not int or not 0 < plan["output_tokens"] <= 512:
        raise ValueError("invalid output budget")
    if len(token_ids) + plan["output_tokens"] > LIMITS["context_tokens"] - 4:
        raise ValueError("request does not fit context")
    expected = native.command(calibration.PROJECT, "{fd}")
    expected[expected.index("--file")] = "--binary-file"
    expected[expected.index("-n") + 1] = str(plan["output_tokens"])
    if plan["command"] != expected:
        raise ValueError("command identity mismatch")
    _pins(plan)
    if time.monotonic() >= deadline:
        raise ValueError("parent deadline during initial binding")
    directory = Path(directory)
    directory.mkdir(exist_ok=False)
    identity = native.sha(json.dumps(plan, sort_keys=True).encode())
    native.save(
        directory / "ATTEMPT.json", {"request_sha256": identity, "generate": generate}
    )
    fd = os.memfd_create("frozen-request", os.MFD_CLOEXEC | os.MFD_ALLOW_SEALING)
    stage, claimed = "preflight", False
    try:
        if os.write(fd, wire) != len(wire):
            raise ValueError("incomplete prompt write")
        os.lseek(fd, 0, os.SEEK_SET)
        fcntl.fcntl(fd, calibration.ADD_SEALS, calibration.SEALS)
        stdout, stderr, runtime, samples = _capture(
            _arguments(plan, fd, True),
            fd,
            min(deadline, time.monotonic() + LIMITS["arm_seconds"]),
        )
        native.save(directory / "PREFLIGHT_RUNTIME.json", runtime)
        native.save(directory / "PREFLIGHT_RESOURCES.json", samples)
        native.save(
            directory / "PREFLIGHT_LOG_HASHES.json",
            {"stdout_sha256": native.sha(stdout), "stderr_sha256": native.sha(stderr)},
        )
        _runtime(runtime)
        gate = calibration.attest(stderr, stdout, wire, token_ids)
        if not re.search(rb"samplers time\s*=\s*0\.00 ms\s*/\s*0 tokens", stderr):
            raise ValueError("zero-sampling evidence missing")
        if (
            native.file_sha(f"/proc/self/fd/{fd}") != plan["wire_sha256"]
            or fcntl.fcntl(fd, calibration.GET_SEALS) != calibration.SEALS
        ):
            raise ValueError("sealed input changed")
        _pins(plan)
        if time.monotonic() >= deadline:
            raise ValueError("parent deadline after input gate")
        native.save(
            directory / "GATE.json",
            {**gate, "request_sha256": identity, "seals": calibration.SEALS},
        )
        if not generate:
            native.save(
                directory / "RESULT.json",
                {
                    "status": "PROBE_PASSED",
                    "response_claimed": False,
                    "generated_responses": 0,
                },
            )
            return
        if time.monotonic() >= deadline:
            raise ValueError("global deadline before claiming response")
        stage = "generation"
        _claim(directory / "RESPONSE_CLAIM.json", identity)
        claimed = True
        stdout, stderr, runtime, samples = _capture(
            _arguments(plan, fd, False),
            fd,
            min(deadline, time.monotonic() + LIMITS["arm_seconds"]),
        )
        # This command omits verbose-prompt; preflight's raw input log never leaves RAM.
        (directory / "stdout.raw").write_bytes(stdout)
        (directory / "stderr.raw").write_bytes(stderr)
        native.save(directory / "RUNTIME.json", runtime)
        native.save(directory / "RESOURCES.json", samples)
        _runtime(runtime)
        _pins(plan)
        if time.monotonic() >= deadline:
            raise ValueError("parent deadline after generation")
        if not stdout.rstrip().endswith(b" [end of text]"):
            raise ValueError("native EOG missing")
        usage = re.search(rb"prompt eval time\s*=.*?/\s*(\d+) tokens", stderr)
        decoded = re.search(rb"(?<!prompt )eval time\s*=.*?/\s*(\d+) runs", stderr)
        if (
            not usage
            or int(usage[1]) != len(token_ids)
            or not decoded
            or int(decoded[1]) > plan["output_tokens"]
        ):
            raise ValueError("generation usage mismatch")
        native.save(
            directory / "RESULT.json",
            {
                "status": "COMPLETED",
                "response_claimed": True,
                "request_sha256": identity,
            },
        )
    except Exception as error:
        native.save(
            directory / "FAILURE.json",
            {
                "stage": stage,
                "response_claimed": claimed
                or (directory / "RESPONSE_CLAIM.json").exists(),
                "error_type": type(error).__name__,
            },
        )
        raise
    finally:
        os.close(fd)
