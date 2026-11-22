"""Failure/lifecycle contracts use retained real loader logs; no model calls."""

import fcntl
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

import request_gate as gate

CAL = gate.CALIBRATION
REG = json.loads((CAL / "REGISTRATION.json").read_bytes())
CASE = REG["cases"]["canonical_lf"]
WIRE = CASE["wire"].encode()
IDS = CASE["variants"]["--binary-file"]["tokens"]
LOG = (CAL / "run-001/cell-02/stderr.raw").read_bytes()
BAD_LOG = (CAL / "run-001/cell-01/stderr.raw").read_bytes()
RUNTIME = json.loads((CAL / "run-001/cell-02/RUNTIME.json").read_bytes())
SAMPLES = [
    json.loads(line)
    for line in (CAL / "run-001/cell-02/resources.jsonl").read_text().splitlines()
]


def make_plan(directory):
    command = gate.native.command(gate.calibration.PROJECT, "{fd}")
    command[command.index("--file")] = "--binary-file"
    return {
        "schema": "request-gate-v1",
        "pins": {},
        "command": command,
        "wire_sha256": gate.native.sha(WIRE),
        "token_ids_sha256": gate.native.sha(json.dumps(IDS).encode()),
        "input_tokens": len(IDS),
        "output_tokens": 512,
        "run_directory": str(directory),
        "response_slots": 1,
    }


class RequestTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.directory = Path(self.tmp.name) / "attempt"
        self.plan = make_plan(self.directory)
        self.runtime = {**RUNTIME, "owned_pid": 0}
        self.calls = []
        self.input_inodes = []

    def tearDown(self):
        self.tmp.cleanup()

    def capture(self, argv, fd, deadline):
        self.calls.append(argv)
        self.input_inodes.append(os.fstat(fd).st_ino)
        self.assertEqual(fcntl.fcntl(fd, gate.calibration.GET_SEALS), 15)
        with self.assertRaises(PermissionError):
            os.write(fd, b"mutation")
        is_probe = argv[argv.index("-n") + 1] == "0"
        self.assertEqual(
            (self.directory / "RESPONSE_CLAIM.json").exists(), not is_probe
        )
        if is_probe:
            return b"\n", LOG, self.runtime, SAMPLES
        return (
            b'{"fixture":true} [end of text]\n',
            f"prompt eval time = 1 ms / {len(IDS)} tokens\neval time = 1 ms / 3 runs\n".encode(),
            self.runtime,
            SAMPLES,
        )

    def run_fixture(self, **kwargs):
        with (
            patch.object(gate, "_pins"),
            patch.object(gate, "_capture", side_effect=self.capture),
        ):
            gate.run_request(self.plan, WIRE, IDS, self.directory, **kwargs)

    def test_generation_only_after_gate_and_durable_claim_same_sealed_input(self):
        self.run_fixture(generate=True)
        self.assertEqual(len(self.calls), 2)
        self.assertEqual(len(set(self.input_inodes)), 1)
        self.assertTrue((self.directory / "GATE.json").exists())
        self.assertEqual(
            json.loads((self.directory / "RESULT.json").read_bytes())["status"],
            "COMPLETED",
        )
        for path in self.directory.iterdir():
            self.assertNotIn(b"Public transport sentinel", path.read_bytes())
            self.assertNotIn(WIRE, path.read_bytes())

    def test_probe_consumes_no_response_and_is_not_a_reusable_permit(self):
        self.run_fixture()
        self.assertEqual(len(self.calls), 1)
        self.assertFalse((self.directory / "RESPONSE_CLAIM.json").exists())
        with self.assertRaises(FileExistsError):
            self.run_fixture(generate=True)
        self.assertEqual(len(self.calls), 1)

    def test_reused_or_redirected_output_cannot_duplicate_response(self):
        self.run_fixture(generate=True)
        with self.assertRaises(FileExistsError):
            self.run_fixture(generate=True)
        with self.assertRaises(ValueError):
            gate.run_request(
                self.plan, WIRE, IDS, self.directory.parent / "copy", generate=True
            )
        self.assertEqual(len(self.calls), 2)

    def test_actual_newline_loss_rejected_before_claim(self):
        with (
            patch.object(gate, "_pins"),
            patch.object(
                gate, "_capture", return_value=(b"\n", BAD_LOG, self.runtime, SAMPLES)
            ) as capture,
        ):
            with self.assertRaisesRegex(ValueError, "loaded bytes"):
                gate.run_request(self.plan, WIRE, IDS, self.directory, generate=True)
        self.assertEqual(capture.call_count, 1)
        self.assertFalse((self.directory / "RESPONSE_CLAIM.json").exists())

    def test_missing_or_wrong_token_or_sampling_attestation_rejected(self):
        variants = [
            b"missing",
            LOG.replace(
                b"number of tokens in prompt = 17", b"number of tokens in prompt = 18"
            ),
            LOG.replace(b"0 tokens", b"1 tokens"),
            LOG.replace(b"-> greedy", b"-> random"),
        ]
        for index, log in enumerate(variants):
            with self.subTest(index=index):
                directory = self.directory.parent / f"negative-{index}"
                plan = {**self.plan, "run_directory": str(directory)}
                with (
                    patch.object(gate, "_pins"),
                    patch.object(
                        gate,
                        "_capture",
                        return_value=(b"\n", log, self.runtime, SAMPLES),
                    ) as capture,
                ):
                    with self.assertRaises(ValueError):
                        gate.run_request(plan, WIRE, IDS, directory, generate=True)
                self.assertEqual(capture.call_count, 1)
                self.assertFalse((directory / "RESPONSE_CLAIM.json").exists())

    def test_changed_asset_after_preflight_blocks_claim(self):
        with (
            patch.object(
                gate, "_pins", side_effect=[None, ValueError("changed asset")]
            ),
            patch.object(gate, "_capture", side_effect=self.capture),
        ):
            with self.assertRaisesRegex(ValueError, "changed asset"):
                gate.run_request(self.plan, WIRE, IDS, self.directory, generate=True)
        self.assertFalse((self.directory / "RESPONSE_CLAIM.json").exists())
        self.assertEqual(len(self.calls), 1)

    def test_failed_generation_preserves_partial_output_and_consumed_claim(self):
        failed = {**self.runtime, "reason": "deadline", "returncode": -15}

        def capture(argv, fd, deadline):
            if argv[argv.index("-n") + 1] == "0":
                return b"\n", LOG, self.runtime, SAMPLES
            return b"partial fixture", b"runtime failure", failed, SAMPLES

        with (
            patch.object(gate, "_pins"),
            patch.object(gate, "_capture", side_effect=capture),
        ):
            with self.assertRaises(ValueError):
                gate.run_request(self.plan, WIRE, IDS, self.directory, generate=True)
        self.assertEqual(
            (self.directory / "stdout.raw").read_bytes(), b"partial fixture"
        )
        self.assertTrue(
            json.loads((self.directory / "FAILURE.json").read_bytes())[
                "response_claimed"
            ]
        )
        with self.assertRaises(FileExistsError):
            self.run_fixture(generate=True)

    def test_claim_sync_failure_is_conservatively_consumed(self):
        with (
            patch.object(gate, "_pins"),
            patch.object(gate, "_capture", side_effect=self.capture),
            patch.object(
                gate.os, "fsync", side_effect=OSError("fixture fsync failure")
            ),
        ):
            with self.assertRaises(OSError):
                gate.run_request(self.plan, WIRE, IDS, self.directory, generate=True)
        self.assertEqual(len(self.calls), 1)
        self.assertTrue(
            json.loads((self.directory / "FAILURE.json").read_bytes())[
                "response_claimed"
            ]
        )

    def test_missing_pins_or_input_identity_or_budget_never_launches(self):
        with patch.object(gate, "_capture") as capture:
            with self.assertRaisesRegex(ValueError, "dependency"):
                gate.run_request(self.plan, WIRE, IDS, self.directory, generate=True)
            for change in (
                {"wire_sha256": "bad"},
                {"token_ids_sha256": "bad"},
                {"output_tokens": 513},
                {"response_slots": 0},
                {"command": []},
            ):
                with self.subTest(change=change), self.assertRaises(ValueError):
                    gate.run_request(
                        {**self.plan, **change},
                        WIRE,
                        IDS,
                        self.directory,
                        generate=True,
                    )
            capture.assert_not_called()


class CaptureTests(unittest.TestCase):
    def test_deadline_forces_only_owned_child(self):
        other = subprocess.Popen([sys.executable, "-c", "import time;time.sleep(10)"])
        fd = os.memfd_create("fixture", os.MFD_CLOEXEC)
        try:
            stdout, _, runtime, _ = gate._capture(
                [
                    sys.executable,
                    "-c",
                    "import signal,time;signal.signal(signal.SIGTERM,signal.SIG_IGN);print('fixture ready',flush=True);time.sleep(10)",
                ],
                fd,
                time.monotonic() + 0.5,
            )
            self.assertEqual(runtime["reason"], "deadline")
            self.assertTrue(runtime["force_kill"] and runtime["stopped"])
            self.assertIn(b"fixture ready", stdout)
            self.assertIsNone(other.poll())
        finally:
            os.close(fd)
            other.terminate()
            other.wait(timeout=2)

    def test_RSS_guard_stops_owned_child(self):
        fd = os.memfd_create("fixture", os.MFD_CLOEXEC)
        try:
            with patch.dict(
                gate.LIMITS, {"maximum_RSS_bytes": 1, "minimum_MemAvailable_bytes": 0}
            ):
                _, _, runtime, _ = gate._capture(
                    [sys.executable, "-c", "import time;time.sleep(10)"],
                    fd,
                    time.monotonic() + 3,
                )
            self.assertEqual(runtime["reason"], "RSS_limit")
            self.assertTrue(runtime["stopped"])
        finally:
            os.close(fd)

    def test_failed_launch_does_not_leak_RAM_capture_FDs(self):
        fd = os.memfd_create("fixture", os.MFD_CLOEXEC)
        try:
            before = set(os.listdir("/proc/self/fd"))
            with self.assertRaises(FileNotFoundError):
                gate._capture(["/nonexistent/fixture"], fd, time.monotonic() + 1)
            self.assertEqual(set(os.listdir("/proc/self/fd")), before)
        finally:
            os.close(fd)


if __name__ == "__main__":
    unittest.main()
