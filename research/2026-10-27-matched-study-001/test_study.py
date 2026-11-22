"""Baseline and shared-deadline contracts; fixture processes only."""

import json
from pathlib import Path
import tempfile
import time
import unittest
from unittest.mock import patch

import baseline_v3
import request_gate
from test_request_gate import IDS, LOG, RUNTIME, SAMPLES, WIRE, make_plan


class BaselineTests(unittest.TestCase):
    def test_sentence_money_and_entity_scope(self):
        records = [
            {
                "memory_id": "a",
                "content": "Order ORD00999 has status shipped, total $123.45.",
            },
            {
                "memory_id": "b",
                "content": "Order ORD00888 has status delivered, total $7.50.",
            },
        ]
        result = baseline_v3.extract(records, "Status and total for ORD00999?")
        self.assertEqual(
            result["response"],
            {
                "order_status": "shipped",
                "order_total": 123.45,
                "evidence_memory_ids": ["a"],
            },
        )

    def test_conflicting_missing_or_ambiguous_request_abstains(self):
        a = {
            "memory_id": "a",
            "content": '{"order_id":"ORD00999","status":"pending","total":12.25}',
        }
        b = {
            "memory_id": "b",
            "content": '{"order_id":"ORD00999","status":"delivered","total":17.25}',
        }
        for records, query in (
            ([a, b], "ORD00999"),
            ([a], "ORD00999 ORD00888"),
            ([a], "no order"),
            ([], "ORD00999"),
        ):
            with self.subTest(query=query):
                self.assertEqual(baseline_v3.extract(records, query)["coverage"], 0)

    def test_invalid_decimal_continuations_are_not_shortened(self):
        for text in ("total $12.345", "total $12.3.45"):
            with self.subTest(text=text):
                r = baseline_v3.extract(
                    [
                        {
                            "memory_id": "x",
                            "content": "Order ORD00999 has status pending, " + text,
                        }
                    ],
                    "ORD00999",
                )
                self.assertIsNone(r["response"]["order_total"])


class ParentDeadlineTests(unittest.TestCase):
    def test_expired_parent_never_opens_attempt(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp) / "arm"
            with patch.object(request_gate, "_capture") as capture:
                with self.assertRaisesRegex(ValueError, "parent deadline"):
                    request_gate.run_request(
                        make_plan(directory),
                        WIRE,
                        IDS,
                        directory,
                        generate=True,
                        parent_deadline=time.monotonic() - 1,
                    )
                capture.assert_not_called()
            self.assertFalse(directory.exists())

    def test_initial_binding_time_counts_towards_parent(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp) / "arm"
            with (
                patch.object(
                    request_gate, "_pins", side_effect=lambda _: time.sleep(0.03)
                ),
                patch.object(request_gate, "_capture") as capture,
            ):
                with self.assertRaisesRegex(ValueError, "during initial binding"):
                    request_gate.run_request(
                        make_plan(directory),
                        WIRE,
                        IDS,
                        directory,
                        generate=True,
                        parent_deadline=time.monotonic() + 0.01,
                    )
                capture.assert_not_called()
            self.assertFalse(directory.exists())

    def test_parent_passed_into_child_and_no_claim_after_gate_expiry(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp) / "arm"
            deadline = time.monotonic() + 0.02

            def capture(argv, fd, actual_deadline):
                self.assertEqual(actual_deadline, deadline)
                time.sleep(0.03)
                return b"\n", LOG, RUNTIME, SAMPLES

            with (
                patch.object(request_gate, "_pins"),
                patch.object(request_gate, "_capture", side_effect=capture),
            ):
                with self.assertRaisesRegex(ValueError, "after input gate"):
                    request_gate.run_request(
                        make_plan(directory),
                        WIRE,
                        IDS,
                        directory,
                        generate=True,
                        parent_deadline=deadline,
                    )
            self.assertFalse((directory / "RESPONSE_CLAIM.json").exists())
            self.assertFalse(
                json.loads((directory / "FAILURE.json").read_bytes())[
                    "response_claimed"
                ]
            )


if __name__ == "__main__":
    unittest.main()
