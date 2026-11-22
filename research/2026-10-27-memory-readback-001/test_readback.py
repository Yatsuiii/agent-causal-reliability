"""Transport/scoring/owned-cleanup fixtures, excluded from model results."""

from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest

from readback import LIMITS, TRAILER, owned_call, score


class ScoringTests(unittest.TestCase):
    def setUp(self):
        self.runtime = {
            "reason": None,
            "returncode": 0,
            "stopped": True,
            "resource_samples": 1,
            "maximum_RSS_bytes": 10000000,
            "minimum_MemAvailable_bytes": 2 * 1024**3,
        }
        self.registration = {
            "arms": {"after": {"active_ids": ["m_010", "m_011"], "input_tokens": 100}},
            "evaluator": {
                "truth": {"order_status": "delivered", "refund_window_days": 30},
                "displayed_values": {
                    "after": {"order_status": "delivered", "refund_window_days": 30}
                },
                "support_ids": {
                    "after": {"order_status": "m_011", "refund_window_days": "m_010"}
                },
            },
        }
        self.response = {
            "order_status": "delivered",
            "refund_window_days": 30,
            "evidence_memory_ids": ["m_010", "m_011"],
        }
        self.stderr = (
            b"prompt eval time = 10 ms / 100 tokens\neval time = 20 ms / 40 runs\n"
        )

    def evaluate(self, value=None, suffix=TRAILER):
        return score(
            json.dumps(self.response if value is None else value).encode() + suffix,
            self.stderr,
            self.runtime,
            "after",
            self.registration,
        )

    def test_complete_transport_and_scoped_fields(self):
        result = self.evaluate()
        self.assertTrue(result["transport_pass"] and result["schema_pass"])
        self.assertTrue(
            all(result["field_truth"].values()) and all(result["support_ids"].values())
        )

    def test_exit_zero_without_eog_is_not_completed(self):
        self.assertFalse(self.evaluate(suffix=b"")["transport_pass"])

    def test_extra_keys_or_boolean_window_or_invisible_citation_reject(self):
        for change in (
            {"extra": "unsupported eligibility"},
            {"refund_window_days": True},
            {"evidence_memory_ids": ["m_hidden"]},
        ):
            with self.subTest(change=change):
                self.assertFalse(
                    self.evaluate({**self.response, **change})["schema_pass"]
                )

    def test_duplicate_keys_cannot_be_collapsed_into_a_pass(self):
        raw = (
            b'{"order_status":"wrong","order_status":"delivered","refund_window_days":30,"evidence_memory_ids":[]}'
            + TRAILER
        )
        result = score(raw, self.stderr, self.runtime, "after", self.registration)
        self.assertFalse(result["schema_pass"])

    def test_usage_mismatch_or_missing_resource_evidence_fails_transport(self):
        self.stderr = (
            b"prompt eval time = 10 ms / 99 tokens\neval time = 20 ms / 40 runs\n"
        )
        self.assertFalse(self.evaluate()["transport_pass"])
        self.stderr = (
            b"prompt eval time = 10 ms / 100 tokens\neval time = 20 ms / 40 runs\n"
        )
        self.runtime["resource_samples"] = 0
        self.assertFalse(self.evaluate()["transport_pass"])


class OwnedProcessTests(unittest.TestCase):
    def test_deadline_forces_only_owned_child_and_leaves_other_child_alive(self):
        other = subprocess.Popen([sys.executable, "-c", "import time;time.sleep(10)"])
        try:
            with tempfile.TemporaryDirectory() as directory:
                limits = {
                    **deepcopy(LIMITS),
                    "minimum_MemAvailable_bytes": 0,
                    "termination_grace_seconds": 0.1,
                }
                result = owned_call(
                    [
                        sys.executable,
                        "-c",
                        "import signal,time;signal.signal(signal.SIGTERM,signal.SIG_IGN);print('ready',flush=True);time.sleep(10)",
                    ],
                    Path(directory) / "run",
                    (),
                    time.monotonic() + 0.5,
                    limits,
                )
                self.assertEqual(result["reason"], "arm_or_global_deadline")
                self.assertTrue(result["force_kill"] and result["stopped"])
                self.assertIsNone(other.poll())
        finally:
            other.terminate()
            other.wait(timeout=2)

    def test_resource_failure_stops_owned_child(self):
        with tempfile.TemporaryDirectory() as directory:
            limits = {
                **deepcopy(LIMITS),
                "maximum_RSS_bytes": 1,
                "minimum_MemAvailable_bytes": 0,
                "termination_grace_seconds": 0.1,
            }
            result = owned_call(
                [sys.executable, "-c", "import time;time.sleep(10)"],
                Path(directory) / "run",
                (),
                time.monotonic() + 3,
                limits,
            )
            self.assertEqual(result["reason"], "RSS_limit")
            self.assertTrue(result["stopped"])


if __name__ == "__main__":
    unittest.main()
