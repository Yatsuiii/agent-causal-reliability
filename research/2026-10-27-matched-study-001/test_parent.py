"""Parent orchestration and response contracts without native model execution."""

from contextlib import redirect_stdout
import io
from pathlib import Path
import tempfile
import time
import unittest
from unittest.mock import patch

import study


class ParentTests(unittest.TestCase):
    def setup_plan(self, root):
        context = {
            "truth": {"order_status": "delivered", "order_total": 7.50},
            "displayed_values": {
                a: {"order_status": "delivered", "order_total": 7.50}
                for a in study.ORDER
            },
            "support_ids": {
                a: {"order_status": "m1", "order_total": "m1"} for a in study.ORDER
            },
        }
        return {
            "output_directory": str(root / "run"),
            "claim_path": str(root / "CLAIM.json"),
            "limits": {"total_seconds": 180},
            "plans": {a: {} for a in study.ORDER},
            "context": context,
            "inputs": {a: {"active_ids": ["m1"]} for a in study.ORDER},
        }

    def test_two_arms_share_deadline_and_parent_claim_cannot_be_reused(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            reg = self.setup_plan(root)
            deadlines = []

            def fake(plan, wire, ids, directory, **kwargs):
                self.assertTrue((root / "CLAIM.json").exists())
                deadlines.append(kwargs["parent_deadline"])
                directory.mkdir()
                (directory / "RESPONSE_CLAIM.json").write_text("{}")
                (directory / "stdout.raw").write_bytes(
                    b'{"order_status":"delivered","order_total":7.5,"evidence_memory_ids":["m1"]} [end of text]\n'
                )

            with (
                patch.object(study.gate, "run_request", side_effect=fake) as run,
                patch.object(study.gate, "_pins"),
                redirect_stdout(io.StringIO()),
            ):
                started = time.monotonic()
                study.dispatch(
                    reg,
                    {a: b"fixture" for a in study.ORDER},
                    {a: [1] for a in study.ORDER},
                    started,
                )
                self.assertEqual(deadlines, [started + 180] * 2)
                self.assertTrue(study.read(root / "run/RESULTS.json")["passed"])
                with self.assertRaises(FileExistsError):
                    study.dispatch(
                        reg,
                        {a: b"fixture" for a in study.ORDER},
                        {a: [1] for a in study.ORDER},
                        time.monotonic(),
                    )
                self.assertEqual(run.call_count, 2)

    def test_first_failure_leaves_second_unexecuted(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            reg = self.setup_plan(root)
            with (
                patch.object(
                    study.gate, "run_request", side_effect=ValueError("fixture failure")
                ) as run,
                patch.object(study.gate, "_pins"),
                redirect_stdout(io.StringIO()),
            ):
                study.dispatch(
                    reg,
                    {a: b"fixture" for a in study.ORDER},
                    {a: [1] for a in study.ORDER},
                    time.monotonic(),
                )
            result = study.read(root / "run/RESULTS.json")
            self.assertEqual(run.call_count, 1)
            self.assertEqual(result["outcomes"]["after"]["status"], "UNEXECUTED")
            self.assertFalse(result["passed"])

    def test_parent_expires_without_claim_or_child(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            reg = self.setup_plan(root)
            with (
                patch.object(study.gate, "run_request") as run,
                self.assertRaises(ValueError),
            ):
                study.dispatch(reg, {}, {}, time.monotonic() - 181)
            run.assert_not_called()
            self.assertFalse((root / "CLAIM.json").exists())


class ScoreTests(unittest.TestCase):
    def test_no_json_repair_duplicate_key_or_nonfinite(self):
        for raw in (
            b"```json\n{}\n``` [end of text]",
            b'{"x":1,"x":2} [end of text]',
            b'{"x":NaN} [end of text]',
            b"{}",
        ):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                study.parse_response(raw)

    def test_exact_money_and_no_boolean_string_or_extra_claims(self):
        root = Path("/fixture")
        context = ParentTests().setup_plan(root)["context"]
        value = {
            "order_status": "delivered",
            "order_total": 7.5,
            "evidence_memory_ids": ["m1"],
        }
        self.assertTrue(
            all(study.assess(value, "after", context, ["m1"])["source_truth"].values())
        )
        for change in (
            {"order_total": True},
            {"order_total": "7.50"},
            {"extra": "unrequested claim"},
            {"evidence_memory_ids": ["hidden"]},
        ):
            with self.subTest(change=change), self.assertRaises(ValueError):
                study.assess({**value, **change}, "after", context, ["m1"])
        self.assertFalse(study.money_equal(7.500001, 7.50))


if __name__ == "__main__":
    unittest.main()
